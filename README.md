# Draw.io Network Topology

让 AI Agent 根据布线矩阵、设备清单或网络配置生成可编辑的 Draw.io 网络拓扑图。图内文字统一使用英文，保留原始设备名、接口名和配置标识。

**示例数据声明**　仓库中的拓扑、主机名、接口、地址和连接关系均为虚拟示例。实际配置、客户数据和生成的图纸请保存在仓库外。发现敏感信息时请按 [安全报告指南](SECURITY.md) 私下反馈。

![Slate V2 Spine-Leaf 示例](assets/slate-v2.png)

[打开可编辑示例](assets/slate-v2.drawio) · [绘图规范](references/topology.md) · [更新记录](CHANGELOG.md)

Spine–Leaf 默认使用 Compact 居中徽标（S、L、BL、SS），Core–Access 默认使用方案 D（蓝色 Core、青绿色 Access）。[查看角色和调用方法](references/topology.md#图标资源)。

## 使用方法

将整个仓库目录放在 `~/.codex/skills/drawio-network-topology/` 下，确保 [SKILL.md](SKILL.md) 位于该目录的第一层。打开新的 Codex 会话，试试下面的请求。

> 使用 $drawio-network-topology 画一张示例图，包含 2 台 Spine、4 台 Leaf 和 4 台双归属服务器。Spine 与 Leaf 通过 100G 全互联，服务器使用双 25G LACP。生成可编辑的 .drawio 文件和 PNG 预览。

跨站点互联可提供两侧 Spine 与 DWDM 的端口映射、DWDM 配对及各路径的暗纤对数。默认输出同页物理全景和光传输详图。

使用实际布线矩阵时，提供 A/B 两端的设备名和端口。可选字段包括速率、线材、机柜、RU 和备注。

> 使用 $drawio-network-topology 根据附件中的 Cabling Matrix 生成物理拓扑。生产与带外管理分两页。若端口重复占用或端点缺失，先列出行号和问题让我确认。

## 默认样式

- Slate V2 冷灰蓝主题，左侧紧凑图例，每项左图右文。
- 白色设备卡片，接口沿四边内置，物理线直接绑定到接口。
- 物理连接统一使用 3 px 实线，带宽按颜色区分。圆筒表示聚合，虚线箭头表示路由或协议会话。
- 支持 VLAN、SVI、VRF、vPC、STP、防火墙 HA 及服务器 Bond 的分层展示。

## 本地验证

Python 3 脚本仅依赖标准库。以下命令从仓库根目录运行。导出 PNG 需要安装 Draw.io 桌面版，并使终端能够调用 `drawio`。

```sh
mkdir -p ../drawio-demo-output
python3 scripts/topology.py assets/slate-v2.drawio
python3 scripts/topology.py --demo ../drawio-demo-output/demo.drawio
drawio -x -f png -o "$PWD/../drawio-demo-output/demo.png" "$PWD/../drawio-demo-output/demo.drawio"
```

[辅助脚本](scripts/topology.py) 提供图形、线型、图例和未压缩 XML 校验功能。布线矩阵由 Agent 读取并转换为图形。脚本校验对象引用和 IP 属性，实际接线仍需对照输入核验。

## 许可

项目原创代码、文档、[交换机角色图标](assets/switches/)、[无线 AP 默认图标](assets/wireless-ap.svg)及 [DWDM 图标](assets/dwdm.svg)采用 [MIT License](LICENSE)。

`assets/network-automation/` 下的 SVG 图标来自 [Network Automation Icons](https://github.com/network-automation/networking-icons/tree/ad5d6e1b988495b1741950e9e8d6201b90224483)，由 Red Hat Ansible 提供。原始图标及其在示例中的副本沿用 [Apache License 2.0](assets/network-automation/LICENSE.md)。分发含图标的文件时请随附该许可。
