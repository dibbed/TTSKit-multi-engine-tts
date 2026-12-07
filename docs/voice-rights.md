# Model and output rights review

Reviewed 2026-12-07. Code licensing, training dataset licensing, weights, voice likeness and generated-output rights are distinct. This is a conservative engineering publication decision, not a legal opinion.

| Voice/provider | Evidence | Publication decision |
| --- | --- | --- |
| Piper Amir medium | Pinned model card identifies CC0 dataset and CC0 base | Local research and synthesis; public sample release requires provenance and review of remaining applicable rights |
| Piper Lessac low/medium | Model cards link Blizzard 2013 research license; commercial use of materials excluded | Research evaluation only; do not redistribute models or comparison audio as unrestricted |
| Piper Kareem medium | Dataset license is not explicit; fine-tuned from Lessac medium | Do not redistribute; investigate dataset and ancestor rights |
| Edge Read Aloud via edge-tts | No equivalent explicit output license to paid Azure Speech established | Do not publish comparative clips without appropriate permission |
| gTTS | Library license does not grant remote-provider output rights | Do not publish comparative clips without appropriate permission |

Sources: [Piper upstream licensing guidance](https://github.com/OHF-Voice/piper1-gpl/blob/main/docs/LICENSING.md), [Lessac research agreement](https://www.cstr.ed.ac.uk/projects/blizzard/2013/lessac_blizzard2013/license.html), [Piper pinned voice catalog](https://huggingface.co/rhasspy/piper-voices/tree/b9110752e0ab85cfcf6fc4606b9a08df4c5c1c25), [Microsoft Q&A clarification (not a license grant)](https://learn.microsoft.com/en-us/answers/questions/5925556/commercial-use-of-edge-read-aloud-voices-via-edge), [Microsoft paid Azure service terms](https://www.microsoft.com/licensing/terms/en-US/productoffering/MicrosoftAzure/EES), [Google terms](https://policies.google.com/terms).

Do not treat the repository MIT license or an upstream repository-wide label as permission to use every model commercially. Existing local comparison files are not included in the repository or release. No automatic download is triggered by synthesis. Review the applicable upstream terms before downloading, using or distributing any model.
