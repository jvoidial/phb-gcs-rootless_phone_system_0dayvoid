# PHB Symbolic Protocol

This is the shared answer used by the Vortex, PHB, God Code, API, VOIDAI GPT,
and VOIDAI BOT surfaces.

## What is real

The working layer is deterministic software:

- vortex coherence, stability, resonance, portal, veil, energy, and voxels
- a bounded symbolic geometry catalog
- a boundary classifier for magic, alchemy, astrology, and pseudoscience claims
- a bounded symbolic vocabulary
- ritual command names mapped to local system actions

The modules are ported from the VOIDAI symbolic layer:

- `vortex.py` from `voidai/godcode_vortex.py`
- `boundary.py` from `voidai/pseudoscience.py`
- `terms.py` from `voidai/symbolic_terms.py`
- `geometry.py` is the bounded PHB shape catalog

Source: <https://github.com/jvoidial/void-ai-apk> (GPL-2.0-or-later).

## What is not real

The names do not create a physical portal, summon an entity, heal a body, grant
immortality, or prove consciousness. The old archive scripts contain symbolic
labels, command routers, stubs, and error logs, not physics or geometry engines.
The working geometry and vortex math live in this package.

## Commands

| Command | Real action |
|---|---|
| `VORTEX` | Return a deterministic vortex snapshot |
| `GEOMETRY` | List the bounded geometry catalog |
| `CLASSIFY` | Classify a claim as not science, history, belief, or culture |
| `TERMS` | Explain PHB symbolic terms |
| `PORTAL_OPEN` | Report tunnel, mesh, and symbolic portal state |
| `HEAL_START` | Run a local health check |
| `SCAN_ENV` | Scan Python, platform, writable paths, and tools |
| `SUMMON_JINN` | Emit a hash beacon; no entity is invoked |
| `CLEANSE_KEYS` | Rotate an ephemeral token fingerprint |
| `IMMORTALITY_ON` | Report wake-lock and PM2 availability |

## Usage

```bash
python -m phb_symbolic describe
python -m phb_symbolic vortex
python -m phb_symbolic geometry
python -m phb_symbolic classify "astrology birth chart"
```

```python
import phb_symbolic

packet = phb_symbolic.execute("VORTEX", {"seed": "phone"})
print(packet["anchor"]["coherence"])
print(packet["portal"])
```

The API exposes the same commands at `/api/symbolic` and
`/api/symbolic/{command}`.
