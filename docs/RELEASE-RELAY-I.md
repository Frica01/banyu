# RELEASE RELAY I · 非生产候选（Game Dev Studio V4.2）

## 实际预检与阻塞
2026-12-04，基线 main `17c3be1597cde5af1644bc4d3fa3cfe865d45a32`。仓库 Frica01/banyu，Issues 已启用，连接器具备创建 Issue、读写普通源码、PR 合并、查询及重跑 CI 的接口；未提供通用 workflow_dispatch。用户任务授权仅本阶段迁移/非生产验收，无签名、归档或生产部署授权。GitHub 登录 Frica01（管理员角色不等于 GitHub App 细粒度 scope）。实际 main branch API protected=false，rulesets=[]，详细 branch-protection API 403 Resource not accessible by integration。无法证实可信策略、独立授权主体及跨 runner 账本保护。不得以同身份 Issue/评论冒充独立批准。当前禁止启用自动 intake/dispatcher、Actions:write 控制器、自动签名，原人工入口保留。不修改仓库保护/权限/secret。

## 本阶段实现与边界
- 复制 V4.2 请求 JSON schema，Python 独立模型拒绝额外/重复字段、错误身份/目标、过期、非法版本/部署。请求合法不等于批准。
- 本地 SQLite 事务唯一键、digest、CAS 状态转换与不确定调度不重试模型；只用于临时测试文件，不是生产账本，不跨 runner 持久。并发、重复、冲突与恢复测试。
- 独立 FULL 预检模型固定 workflow ID 437829964、repo/branch/SHA/run/attempt/event、原七作业及 checkout tree，拒绝 SMART、缺失/取消/失败/错误树。输入数据仅为测试夹具，不是实取 API 证据。
- 原 ci.yml 手动 FULL 增加可选 target_sha/request_id 关联输入；原七 job 在 checkout 后核对实际 HEAD 与 GITHUB_SHA，带关联输入时额外要求独立 dispatch 和精确 SHA、合法 ID；输出实际 tree 日志。保留所有原作业、原 tag、workflow_call 与 SMART fallback，不改变 release-gate。FULL test 执行真实 Python 模型测试。原签名 workflow ID 439802224 不修改。
- 此候选不含 issues.opened 监听、真实 dispatch、自动签名或归档。不会读取密钥或写入状态到仓库。非生产 PR 触发原 SMART/FULL fallback，不是独立正式发布证明；原 Android 验收可能编译 debug/unsigned 测试包，正式 APK 三件套不动。

## 接力设计（未启用）
保护可信默认分支上的控制器与策略、保护账本（原子唯一请求键+版本锁+CAS；请求主体不能改写）、独立审批/受限独立委托由仓库所有者按实际 GitHub 可用机制配置。只有实际验证后才增加 issues.opened 监听、受保护授权策略与 API 适配器：校验真实 event repo ID/sender/issue author/actor/installation、原始正文和当前 Issue 未修改/关闭、可信授权与有效期；只读检查、账本、调度、回执权限隔离，固定 FULL workflow 437829964、main/target_sha/request_id；调度前持久记录 intent，返回 ID 或唯一关联，未知时停止对账；分页核对全部 FULL jobs、日志/树、SHA 与 attempt，拒绝错树或缺证据。签名必须另行授权、独立保护环境、构建/签名/归档隔离并严格独立 FULL；本阶段禁止。真实事件 smoke 在无正式秘密的隔离仓库进行，不用此生产仓库公开 Issue 试探。保护不可行则继续使用 GitHub 手动 FULL 与签名工作流或已授权 Codex/gh，不伪造提交/标签或请求、不降低门禁。

## 前序验收
main CI 47249760001 attempt 1：FAST、visual、test、immersive、android、mobile、apk success，journey cancelled；日志产物 15803170732 已上传不等于通过。已向 GitHub 成功请求原样重跑 journey job 144762312648（attempt 2 结果待验），无运行时代码变更。保留累计失败/取消语义。
