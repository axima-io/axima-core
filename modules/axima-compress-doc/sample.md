# axima-compress-doc 示例文档

这是一段正文描述，压缩时应当被丢弃，只保留结构。

## 这是什么

结构感知文档压缩保留标题层级。

### 特点

- 保留标题层级
- 保留列表项
- 保留代码语言标记

## 如何使用

正文段落会被丢弃。

```python
from doc import compress_doc
outline = compress_doc(text)
```

## 免费

Axima 全系列完全免费。
