# pf-rsc-pack

- `java.zip`: Java resource pack. `bedrock/`: Bedrock packs that Geyser downloads through `advanced.resource-pack-urls`
  (raw.githubusercontent.com links; GitHub Release assets fail Geyser's `application/zip` check).
- Publish Bedrock packs with `python tools/publish_bedrock.py`; it bumps the manifest version when content changes.
- Pack order on clients comes from the pack UUIDs, not file names. Keep UUIDs unchanged.

## Remind the owner

Whenever work touches this repo, ModelEngine models, or Bedrock packs, remind the owner (in Spanish):
ModelEngine ya no se actualiza solo. Cada vez que cambies modelos, copiá el `generated_pack.zip` nuevo a `_incoming/`,
corré el script, pusheá y reiniciá. Si no, los jugadores de Bedrock ven los modelos viejos.
