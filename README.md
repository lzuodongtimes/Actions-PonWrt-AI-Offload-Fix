# Actions-Airoha-AN7581-AN7583

XG-040G-MD（AN7581）/ XG-040G-MF（AN7583）的 PonWrt 自动编译。

## 做什么

源码默认只在路由模式下走 NPU 硬件转发。本仓库的补丁链把桥接载荷（br-wan + pon0 tagged VLAN）也卸载到 PPE：

- 947-950：驱动侧 L2B 卸载入口、tag 层数口径、出口方向判定
- 951：桥接硬件诊断（debugfs 计数）
- 952：忽略 vid=0 的 802.1Q PUSH
- 953：nft VLAN 主机序 + 干跑开关
- 954：桥接出口侧非 PON 端口不插 tag（模式 B）

## 仓库结构

整个构建只有一个 workflow：`.github/workflows/build.yml`。

它自己就是构建引擎：读取固定提交里的构建配方、逐条执行 15 个构建步骤、在第 7 步后注入 952/953/954、产出 an7581 与 an7583 两套固件、发布 Release。

- 构建配方：提交 `62d580b1` 的 `.github/workflows/build.yml`（历史里保留了完整 15 步脚本）
- 952/953/954 载荷：提交 `0f1af457` 的 `patches/*.b64.txt`，解压后逐份 sha256 校验

## 触发

推送任何对 `.github/workflows/build.yml` 的改动，或在 Actions 页面手动 Run workflow。

产物发布为 tag `ponwrt-final-v<run_number>`，内含两套 `*sysupgrade*.itb`。

## 设备侧运行期参数

已持久化在设备 `/etc/rc.local`（备份 `/etc/rc.local.bak`）：

- `nft_bridge_offload=1`
- `bridge_tag_ingress=0`
- `bridge_lan_no_tag=0`
- `bridge_ingress_etype=34916`

改完调 `/etc/init.d/firewall restart`（reload 不会重挂卸载）。
