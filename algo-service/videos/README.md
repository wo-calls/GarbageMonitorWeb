# videos

用于存放模拟摄像头推流演示视频。

## 默认文件

- 默认路径：`videos/sample1.mp4`
- 可通过环境变量 `SIMULATED_VIDEO_PATH` 指向其他文件（支持绝对路径或相对 `algo-service` 路径）

## 建议

- 建议使用 H.264 编码的 MP4，兼容性更好。
- 若视频无法打开，请检查 OpenCV/FFmpeg 支持情况。
