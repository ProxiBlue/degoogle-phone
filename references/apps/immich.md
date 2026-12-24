# Immich photo migration

Use for customer-supplied Immich, Google Photos migration, media storage planning and recovery checks.

1. Confirm server owner, trusted HTTPS, supported app and server versions, free capacity and a separate backup destination. Ask the owner to authenticate privately. Check initial library size, monthly growth, originals, motion photos, videos, album membership, shared items and cloud-only assets. A phone scan misses cloud-only files.
2. Price original media, previews, transcodes, database, spare capacity, independent backups and download traffic separately. Include a full exit download. Pause before exceeding an agreed cap. No cloud purchases under this skill.
3. Start with approved samples. Compare original file hashes after download, capture dates, time zones, video playback and album membership. Record any transformations. Test background uploads over Wi-Fi, after reboot and after an offline interval. Avoid duplicate uploads from two backup tools.
4. Reconcile missing and duplicate items. Require a separate backup of database and media and a compatible-version restore rehearsal. Verify restored originals and metadata. A database dump alone cannot recover media. Keep source libraries, subscriptions and local originals intact. Do not use free-up-space or trash-emptying actions.
5. For a move home, inventory deployment configuration, versions, storage mounts, DNS and credentials. Restore an isolated copy before switching clients. Keep the previous endpoint available for rollback. Leave hosting and deletion decisions to the owner.

No Immich server yet: offer the Photos table in [hosted options](../services.md). The owner signs up and pays in private, then start at step 1.

[Requirements](https://docs.immich.app/install/requirements/) · [Backup and restore](https://docs.immich.app/administration/backup-and-restore/)
