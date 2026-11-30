# ADR 0005: Debounced, cancellable, windowed preview rendering on a worker thread

Status: Proposed (2026-11-30)

## Context
G3: after a setting change, the processed audio must be audible within **1 s** for a 3-minute stereo 44.1 kHz file (about 8 M frames). G8 requires files of up to 30 minutes to work. Rendering must never block the UI. Some effects (Reverse, Reverse echo, Speed change, Normalize) need the **whole clip** and cannot be rendered from an arbitrary window.

## Decision
1. **Immutable chain snapshot.** Every edit produces a new `ChainSnapshot` (effects, order, bypass flags, parameters) with an increasing **generation number**.
2. **Debounce** edits for 150 ms in the UI thread, then submit a render job to a single **render worker thread** (`QThread`). pedalboard releases the GIL, so the UI stays responsive.
3. **Two-phase render:**
   - *Phase A, playhead window.* If no whole-clip effect is enabled, render about 10 s from the playhead, with a pre-roll for filter and reverb state, and hot-swap it into the player so the change is heard right away.
   - *Phase B, full render.* Render the full clip in chunks of about 1 s. Before each chunk, check whether a newer generation exists; if so, abandon the job (**cooperative cancellation**). When done, swap in the full buffer and update the waveform peak cache.
   - If a whole-clip effect is enabled, skip Phase A and render the full clip. At the expected sizes this is still within budget (spike S2 will verify).
4. **Results with a stale generation are discarded.** Only the latest snapshot can reach the player.
5. **Export** reuses the same renderer in streaming mode (read chunk → process → write chunk), so long files need no second full buffer. The exception is a chain with a whole-clip effect, which must render in memory.
6. **Optimisation backlog (not v1 unless S2 fails):** cache the output of the unchanged chain prefix, so that editing effect *k* re-renders only from *k* onwards.

## Consequences
- + Meets G3 with headroom on typical chains. The UI never freezes.
- + The same code path serves preview and export, so what you hear is what you get (G6 round-trip).
- − Phase A output can differ slightly from the full render at the window edges, for example in reverb tails. Phase B replaces it within a few seconds.
- − Memory: a 30-minute 48 kHz stereo float32 buffer is about 690 MB. Holding the original and processed buffers needs about 1.4 GB. Warn above a soft limit (default 15 minutes; open question).
