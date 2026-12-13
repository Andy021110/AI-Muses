# 为系列增加一件作品

作品按角色分组。一个角色可以有多件作品，每件作品有独立的封面、短片和链接。

1. 在 `characters/<角色>/<作品>/` 下放入 `cover.jpg` 和 `README.md`。选取成片中的一帧，沿用画面比例。说明里写下角色设定和一个值得留意的瞬间。
2. 在 `works.json` 添加记录。数组顺序决定画廊顺序。每项记录作品路径、标题、画面描述、秒数、尺寸、声音、BV 号和最终成片的 SHA-256。使用 `shasum -a 256 文件名.mp4` 核对这次发布的版本。
3. 网页媒体按短名分目录。每个目录有 `index.html`、`cover.jpg`、首页静音预览 `loop.mp4`、带声音的轻量版 `stream.mp4` 和原片 `<短名>.mp4`。成片由个人站托管，工程、试片和分轨留在本地。
4. 补充 [素材说明](../NOTICE.md)，确认封面与成片一致，分别检查手机和桌面的裁切、静音、全屏、首尾衔接及返回路径。

若只公开封面与介绍，可在作品记录中添加 `"gallery_only": true`，省略 BV 号和成片校验值。这类作品只链接到仓库内的介绍页，不会进入个人站清单。成片上线后再补充发布信息并移除该字段。

在仓库根目录执行以下命令更新画廊并检查结果。基础检查使用 Python 3 标准库。

```sh
python3 tools/gallery.py
python3 tools/gallery.py --check
```

本地有个人站工程和 ffprobe 时，可同时核验原片校验值、时长、宽高比、音轨和封面，并输出主页需要的作品清单。将下方路径换成对应的工程位置。此命令只写本地清单，不上传或部署。

```sh
python3 tools/gallery.py --check --media /path/to/site/public --export-site /path/to/site/src/data/muses.ts
```
