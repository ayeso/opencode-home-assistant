---
name: ha-voice-assist-intents
description: >-
  Create custom Home Assistant Assist voice sentences (`/homeassistant/custom_sentences/en/*.yaml`),
  `intent_script:` spoken responses, and sentence-triggered automations (`trigger: conversation`).
  Activate whenever the user mentions Voice, Assist, wake words, or custom spoken commands.
---

# Home Assistant Voice Assist & Custom Sentences Skill

## 1. Fastest Method: Sentence-Triggered Automations (`trigger: conversation`)
No restart required! Any automation can register custom spoken phrases directly with Home Assistant Assist and return a spoken response via `set_conversation_response`:

```yaml
- id: "voice_movie_time"
  alias: "Voice - Start Movie Time"
  description: "Dims lights, closes blinds, and replies via Assist"
  mode: single
  triggers:
    - trigger: conversation
      command:
        - "it's movie time"
        - "start movie [mode|night]"
        - "dim the lights for a movie"
  actions:
    - action: light.turn_on
      target:
        entity_id: light.living_room
      data:
        brightness_pct: 15
    - set_conversation_response: "Movie mode activated. Dimming the living room lights."
```
Hot-reload immediately with `ha-api check && ha-api reload automations`!

## 2. Parameterized Custom Intents (`custom_sentences/` + `intent_script:`)
When you need slot extraction (lists/wildcards) across multiple rooms or actions:
1. Create `/homeassistant/custom_sentences/en/custom_status.yaml`:
   ```yaml
   language: "en"
   intents:
     CheckElectricityLoad:
       data:
         - sentences:
             - "(what is|how much) power [are we|is the house] using [right now]"
   ```
2. Add `intent_script:` in `/homeassistant/configuration.yaml`:
   ```yaml
   intent_script:
     CheckElectricityLoad:
       speech:
         text: "The house is currently drawing {{ states('sensor.total_house_power') }} watts."
   ```
3. Validate with `ha-api check` and reload conversation intents (`ha-api call conversation.reload '{}'`).
