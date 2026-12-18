# PPTX 性能报告

Kimi 数据用于衡量速度差距，不能用于判定 OfficeKit 的保真结果。

这组数据只覆盖 import，不能说明 render 性能。`提交标识` 的 import 峰值为 191.9 MiB。

C# NativeAOT 负责 codec，不需要用 Go 重写。

private transport 2 在 checksum 失败时拒绝请求。本轮未运行 Linux CI。
