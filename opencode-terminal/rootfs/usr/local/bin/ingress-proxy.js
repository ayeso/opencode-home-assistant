#!/usr/bin/env node
/**
 * Lightweight Ingress HTTP + WebSocket Proxy & Image Upload Receiver
 *
 * Listens on Home Assistant Ingress port 7681:
 *  - POST * /__opencode_upload -> saves browser/mobile screenshots to
 *    /tmp/opencode-uploads/ so OpenCode can inspect them via @/tmp/opencode-uploads/...
 *  - All other HTTP & WebSocket traffic -> streamed transparently to ttyd on 127.0.0.1:7682
 */
'use strict';

const http = require('node:http');
const net = require('node:net');
const fs = require('node:fs');
const path = require('node:path');
const crypto = require('node:crypto');

const LISTEN_HOST = process.env.INGRESS_HOST || '0.0.0.0';
const LISTEN_PORT = Number(process.env.INGRESS_PORT || 7681);
const TTYD_HOST = process.env.TTYD_INTERNAL_HOST || '127.0.0.1';
const TTYD_PORT = Number(process.env.TTYD_INTERNAL_PORT || 7682);
const UPLOAD_DIR = process.env.OPENCODE_UPLOAD_DIR || '/tmp/opencode-uploads';
const MAX_UPLOAD_BYTES = 20 * 1024 * 1024; // 20 MB JSON body limit

const ALLOWED_EXTS = new Set(['.png', '.jpg', '.jpeg', '.webp', '.gif']);

function handleImageUpload(req, res) {
  let body = '';
  let size = 0;

  req.setEncoding('utf8');
  req.on('data', (chunk) => {
    size += Buffer.byteLength(chunk, 'utf8');
    if (size > MAX_UPLOAD_BYTES) {
      res.writeHead(413, { 'Content-Type': 'application/json' });
      res.end(JSON.stringify({ ok: false, error: 'Image exceeds 15MB limit' }));
      req.destroy();
      return;
    }
    body += chunk;
  });

  req.on('end', () => {
    try {
      const payload = JSON.parse(body || '{}');
      const rawName = String(payload.filename || 'screenshot.png');
      let ext = path.extname(rawName).toLowerCase();
      if (!ALLOWED_EXTS.has(ext)) ext = '.png';

      let b64 = String(payload.dataBase64 || '');
      const commaIdx = b64.indexOf(',');
      if (b64.startsWith('data:') && commaIdx !== -1) {
        b64 = b64.slice(commaIdx + 1);
      }
      if (!b64) {
        res.writeHead(400, { 'Content-Type': 'application/json' });
        res.end(JSON.stringify({ ok: false, error: 'Empty image payload' }));
        return;
      }

      const buf = Buffer.from(b64, 'base64');
      fs.mkdirSync(UPLOAD_DIR, { recursive: true });

      const now = new Date();
      const stamp = [
        now.getFullYear(),
        String(now.getMonth() + 1).padStart(2, '0'),
        String(now.getDate()).padStart(2, '0'),
        '_',
        String(now.getHours()).padStart(2, '0'),
        String(now.getMinutes()).padStart(2, '0'),
        String(now.getSeconds()).padStart(2, '0'),
      ].join('');
      const rand = crypto.randomBytes(2).toString('hex');
      const outPath = path.join(UPLOAD_DIR, `img_${stamp}_${rand}${ext}`);

      fs.writeFileSync(outPath, buf);
      res.writeHead(200, { 'Content-Type': 'application/json' });
      res.end(JSON.stringify({ ok: true, path: outPath, bytes: buf.length }));
    } catch (err) {
      res.writeHead(400, { 'Content-Type': 'application/json' });
      res.end(JSON.stringify({ ok: false, error: String(err.message || err) }));
    }
  });
}

const server = http.createServer((req, res) => {
  const urlPath = (req.url || '/').split('?')[0];
  if (req.method === 'POST' && urlPath.endsWith('/__opencode_upload')) {
    handleImageUpload(req, res);
    return;
  }

  const proxyReq = http.request(
    {
      host: TTYD_HOST,
      port: TTYD_PORT,
      method: req.method,
      path: req.url,
      headers: req.headers,
    },
    (proxyRes) => {
      res.writeHead(proxyRes.statusCode || 502, proxyRes.headers);
      proxyRes.pipe(res);
    }
  );

  proxyReq.on('error', () => {
    if (!res.headersSent) {
      res.writeHead(502, { 'Content-Type': 'text/plain' });
    }
    res.end('Waiting for ttyd terminal backend...');
  });

  req.pipe(proxyReq);
});

server.on('upgrade', (req, clientSocket, head) => {
  clientSocket.setNoDelay(true);
  const upstream = net.connect(TTYD_PORT, TTYD_HOST, () => {
    upstream.setNoDelay(true);
    const lines = [`${req.method} ${req.url} HTTP/${req.httpVersion}`];
    for (let i = 0; i < req.rawHeaders.length; i += 2) {
      lines.push(`${req.rawHeaders[i]}: ${req.rawHeaders[i + 1]}`);
    }
    lines.push('', '');
    upstream.write(lines.join('\r\n'));
    if (head && head.length) {
      upstream.write(head);
    }
    upstream.pipe(clientSocket);
    clientSocket.pipe(upstream);
  });

  upstream.on('error', () => clientSocket.destroy());
  clientSocket.on('error', () => upstream.destroy());
});

server.listen(LISTEN_PORT, LISTEN_HOST, () => {
  process.stdout.write(
    `[ingress-proxy] Listening on ${LISTEN_HOST}:${LISTEN_PORT} -> ttyd ${TTYD_HOST}:${TTYD_PORT}\n`
  );
});
