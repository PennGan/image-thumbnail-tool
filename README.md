# Image Thumbnail Script

`make_thumbnails.py` 用来把指定文件夹中的选定图片缩小成缩略图，并输出到另一个目录。

## 功能

- 只处理你指定的图片文件，或者用 `--all` 批量处理整个目录
- 按最大宽高缩放，自动保持原图比例
- 输出到指定目录
- 如果源文件在子目录里，会保留原有子目录结构
- 支持常见图片格式：`.jpg`、`.jpeg`、`.png`、`.webp`、`.bmp`、`.tif`、`.tiff`

## 依赖

- Python 3
- Pillow

安装 Pillow：

```bash
python3 -m pip install Pillow
```

## 用法

```bash
python3 make_thumbnails.py 输入文件夹 输出文件夹 文件1 文件2 文件3
```

例如：

```bash
python3 make_thumbnails.py \
  "/Users/ganpeng/Pictures/source" \
  "/Users/ganpeng/Pictures/thumbs" \
  "a.jpg" \
  "sub/b.png"
```

这会把：

- `/Users/ganpeng/Pictures/source/a.jpg`
- `/Users/ganpeng/Pictures/source/sub/b.png`

缩小后输出到：

- `/Users/ganpeng/Pictures/thumbs/a.jpg`
- `/Users/ganpeng/Pictures/thumbs/sub/b.png`

## 常用选项

设置最大宽高：

```bash
python3 make_thumbnails.py INPUT_DIR OUTPUT_DIR a.jpg --max-width 3000 --max-height 3000
```

批量处理整个目录：

```bash
python3 make_thumbnails.py INPUT_DIR OUTPUT_DIR --all
```

允许覆盖目标文件：

```bash
python3 make_thumbnails.py INPUT_DIR OUTPUT_DIR a.jpg --overwrite
```

设置压缩质量（适用于 JPG / WebP）：

```bash
python3 make_thumbnails.py INPUT_DIR OUTPUT_DIR a.jpg --quality 80
```

## 说明

- 默认最大尺寸是 `512 x 512`
- 图片只会缩小，不会被放大
- `--all` 会递归处理输入目录下的所有支持格式图片
- 不允许同时传入文件列表和 `--all`
