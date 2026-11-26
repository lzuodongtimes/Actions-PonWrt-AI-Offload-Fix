Actions-Airoha-AN7581-AN7583

XG-040G-MD (AN7581)

XG-040G-MF (AN7583)

PonWrt 全机型构建（含流表卸载修复 · 实验版）
基于 pbs05/ponwrt 源码，构建 Nokia XG-040G 系列（an7581 / an7583 全部设备）固件。
这是实验/验证版本：在主线基础上额外修好了桥接流表卸载的封装问题，并重新打开硬件卸载（PPE），用于真机验证。
相对主线多做了什么
新增 676-net-bridge-encap-push.patch
桥的 flow offload 命中后，出口只按内层协议重建以太头，PPPoE 会话头（SID 非 0）和 VLAN 标签会丢失，发出去变成裸 IP，对端不回包——这正是"一开卸载就断网"的成因。补丁在 nf_flow_queue_xmit() 里、造以太头之前，按 tuplehash[!dir].tuple.encap[] 逆序把 VLAN（4 字节）和 PPPoE（6 字节会话头 + 2 字节 PPP 协议字）压回去。
firewall.config 默认启用硬件卸载
defaults 段补 option flow_offloading_hw 1。fw4 只有看到这行才会给 table bridge fw4 打上 flags offload，NPU 才真正参与；否则硬件卸载形同关闭。
主线已有的其它改动（删 980 恢复 GRO 默认开、MD 的 ARTIFACTS、Aurora 主题、菜单裁剪、fkwnopd 处理、包名改名、设备筛选）在本仓库同样保留。
触发方式
只有手动触发和每 6 小时轮询两种入口；轮询同样只在 pbs05 上游有变化时才真正编译
带 concurrency 保护，避免重复排队
产物
Release tag：ponwrt-offload-v<run号>
附件含 sysupgrade.itb、recovery.itb，MD 另有 preloader.bin、bl31-uboot.fip
真机验证判读
cat /sys/kernel/debug/ppe/bind：出现 BND 行说明流已绑进 PPE
测速同时 grep -c OFFLOAD /proc/net/nf_conntrack 不持续增长，说明流量确实走硬件而不是软件快路径
全程不应断网；吞吐应不低于主线版本
安全网：fw4 在生成配置前会用 nft -c 实试一次硬件流表，驱动不接受时会打印 "Hardware flow offloading unavailable, falling back to software offloading" 并自动清掉该开关，退回软件卸载。
与其它仓库的区别

删 980（GRO）
676 封装回压
flow_offloading_hw
ponwrt-all（主线）
是
否
否
本仓库
是
是
是
ponwrt-all-stock
否
否
否

验证通过后，本仓库的这两处改动应并入主线，随后本仓库即可归档。
