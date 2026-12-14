# Unraid templates

Unraid Community Applications templates for my projects.

| App | Template | What it is |
|---|---|---|
| [Riparr](https://github.com/rukas/riparr) | [riparr.xml](riparr.xml) | Rips Blu-rays, DVDs and 4K UHD discs with MakeMKV and files them into your Plex or Jellyfin library with the right names. |

## Installing a template by hand

Until a template is listed in Community Applications, you can add it yourself. On the Unraid
server, save the XML into the user templates folder:

```bash
wget -O /boot/config/plugins/dockerMan/templates-user/my-riparr.xml https://raw.githubusercontent.com/rukas/unraid-templates/main/riparr.xml
```

Then go to **Docker → Add Container** and pick it from the **Template** list.

## Riparr notes

- The **Optical drive** field passes `/dev/sr0` into the container. Run `ls /dev/sr*` on the
  server if yours is different.
- **Optical drive (SCSI generic)** passes the same drive's `sg` node, which MakeMKV reads discs
  through; without it, scans find no titles. Hard disks get `sg` nodes too, so it isn't always
  `/dev/sg0`: run `ls /sys/block/sr0/device/scsi_generic` on the server and use the name it prints.
- If the server has no drive and every drive is on a Riparr Agent, click **Remove** next to
  both drive fields and set **Use this server's drives** to `false`. Leaving the field blank
  doesn't work: Unraid still passes an empty device, and the container won't start.
- MakeMKV isn't in the image. The container downloads and builds it on first start, which takes
  a few minutes, and you have to set **Accept MakeMKV EULA** to `yes` first.
- Every Riparr setting is in the template too, under **Show more settings**, blank by default.
  Blank means Riparr uses what you set on its Settings page; filling one in overrides that setting
  and locks it on the Settings page.
- Riparr has no login of its own. Keep it on your home network.

Problems with a template or the app: [open an issue on the app's repository](https://github.com/rukas/riparr/issues).

## License

The templates in this repository are MIT licensed; see [LICENSE](LICENSE). Each app has its own
license in its own repository.
