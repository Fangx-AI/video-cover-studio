# 墨芽完整参考图库

统计与抓取时间范围以 [collections.json](collections.json) 为准。本地迁入核验日期为2026-12-08；点赞来自2026年10月的可见抓取快照，不是本次实时访问平台的结果。

| 文件 | 含义 |
|---|---|
| catalog.jsonl | 5,499条当前有效collection+note记录，来自5,485篇不同笔记，引用5,490种图片字节 |
| inventory.jsonl | 5,733张全库存图片，按实际SHA跨库去重，保留全部历史图片 |
| history.jsonl | 266条归一化历史/失败快照，不进入当前推荐，不是原始尝试日志逐行复制 |
| collections.json | 两库统计、交集、抓取时间、核验日期和校验结果 |

通用库1,569条、32个领域；AI库3,930条，3,929张当前去重主图。两库14篇笔记有重合，8张当前图有相同字节，因此不能直接把两个数量相加当全局独立数量。全库存另有243张仅属于历史的图片。

每条当前案例保存 `id`、`collection`、`note_id`、`title`、`author`（可见公开名称）、`category`、`query`（采集入口关键词）、`captured_at`、`likes`、`likes_text`、`source_url`、`sha256`、`image`、`width`、`height`、`source_method` 和 `evidence_status`。未知点赞为null。当前推荐状态为captured_snapshot，历史/失败状态为historical_snapshot/download_failed。

图片路径相对于Skill根目录，格式为 `assets/reference-covers/前两位SHA/完整SHA.实际扩展名`。检索工具返回对应绝对路径供宿主查看；文件不会从私人服务器动态加载。历史索引保留不同采集版本，但同图或同笔记不在搜索结果中占多个对标位。

公开索引按字段白名单生成，原帖地址规范化为不带签名参数的 `https://www.xiaohongshu.com/explore/noteId`。不搬入Cookie、浏览器会话、原始DOM、签名CDN地址或本机私人目录。

AI当前记录的历史可见点赞全部不少于1,000；通用库1568条有点赞，最低为2，不能把所有通用案例称为“千赞”。图片存在、哈希正确与“这种构图造成高点赞”是不同命题。

`python scripts/moya_library.py verify --hashes`（在Skill根目录运行）可复核所有当前引用与全库存图片。素材权利与代码MIT许可分开，见 [NOTICE](../NOTICE)。
