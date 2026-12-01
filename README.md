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
- If the server has no drive and every drive is on a Riparr Agent, click **Remove** next to
  **Optical drive** and set **Use this server's drives** to `false`. Leaving the field blank
  doesn't work: Unraid still passes an empty device, and the container won't start.
- MakeMKV isn't in the image. The container downloads and builds it on first start, which takes
  a few minutes, and you have to set **Accept MakeMKV EULA** to `yes` first.
- Every Riparr setting is in the template too, under **Show more settings**, blank by default.
  Blank means Riparr uses what you set on its Settings page; filling one in overrides that setting
  and locks it on the Settings page. The variables have short names like `PLEX_TOKEN` and
  `AI_MODEL`.
- The web page is on port 5193. Riparr used port 8080 before. If you installed it then, click
  **Edit** next to **WebUI Port** after updating and set its container port to 5193. The host port
  can stay 8080 if you want to keep your old address.
- Riparr has no login of its own. Keep it on your home network.

Problems with a template or the app: [open an issue on the app's repository](https://github.com/rukas/riparr/issues).

## License

The templates in this repository are MIT licensed; see [LICENSE](LICENSE). Each app has its own
license in its own repository.
