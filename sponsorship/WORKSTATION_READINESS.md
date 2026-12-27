# Workstation offer screening and workload evidence — 2026-12-26

Private sponsorship planning only. No recipient contacted, proposal sent, purchase, engine migration or milestone closure. Existing sponsor tracker specifications remain unchanged. Compare each future written offer to the following checklist, record pass/exception/unknown, and obtain approval for material exceptions.

| Component | Existing project minimum | Preferred |
|---|---|---|
| CPU | 8 cores | 16–32 |
| GPU | 12 GB VRAM, DX12 SM6 and hardware ray tracing | 24 GB VRAM |
| Memory | 32 GB | 64–128 GB |
| Storage | 1 TB NVMe system + 1 TB project | 2 TB + 4 TB |
| Backup | 2 TB | 4–8 TB |
| OS and platform | Licensed Windows 11, compatible/expandable motherboard and adequate power/cooling | Verify exact component compatibility |
| Accessories and logistics | Existing tracker peripherals, Ethernet, protection, sponsor-paid insured shipping | Written warranty, return and ownership terms; no mandatory out-of-pocket costs |

Epic's UE5 hardware guidance recommends 32 GB RAM, 8 GB graphics RAM and a quad-core processor. Lumen hardware ray tracing and Nanite have additional graphics API/feature requirements. Blender recommends 8 cores, 32 GB RAM and 8 GB VRAM. The existing project floor retains extra graphics headroom; these general recommendations are not proof of DEAD SIGNAL performance. Verify exact GPU model, driver and feature support before accepting an offer. No new specifications approved or required purchases.

Official references reviewed 2026-12-26:
- Unreal hardware: https://dev.epicgames.com/documentation/en-us/unreal-engine/hardware-and-software-specifications-for-unreal-engine
- Blender hardware: https://www.blender.org/download/requirements/
- Unreal license: https://www.unrealengine.com/license (development access and future royalty/seat obligations depend on license and use; no future legal guarantee).
- Blender: https://www.blender.org/about/license/ (GPL application; output is not automatically subject to GPL).
- Godot: https://godotengine.org/license/ (MIT and required notices).
- FFmpeg: https://www.ffmpeg.org/legal.html (build/configuration and redistribution affect conditions).
Review actual versions, assets, libraries, rights, notices and intended distribution before migration or publication. Remaining tool and asset-specific reviews open. No software purchase.

## Measured workload
Existing Blender 4.3.2, six CPU threads, Cycles, frame 75 of private V2 motion proxy, no denoising, same scene, warmup discarded. Median of two independent timed renders: 480×270/6 samples 0.638 s, 480×270/32 samples 2.784 s; single 960×540/32 sample render 9.806 s. Approximately 15.4× the measured baseline for the last settings. Raw data in workstation_benchmark.json. This is not a GPU, target workstation, 144-frame render, final footage, or frame-rate estimate. Do not extrapolate it into a sponsor performance guarantee.

On any delivered hardware, repeat same scene/settings and log CPU/GPU modes, exact driver, temperature, peak memory, sample counts, wall time, failures and output quality; then validate representative heavier scenes, sustained editing/rendering, storage and backup/recovery. Record acceptance only after actual inspection and test. Keep B01, B03 and B05 open pending full qualification; no external communication.
