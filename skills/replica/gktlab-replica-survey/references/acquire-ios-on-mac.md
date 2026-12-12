# 取包：Mac 上运行的 iOS 版

状态：**根据 colony-flow 项目已有证据整理，其中标"待确认"的部分尚未核实，需用户补充**。

## 已有证据（colony-flow 1.1.59）

- 原版安装在 `/Applications/<App>.app`，实际 iOS 包位于 `Wrapper/<App>.app`。`Info.plist` 可读出 bundle id、版本、`DTPlatformName=iphoneos`。
- 工作副本中的 `UnityFramework`、`global-metadata.dat`、`level0`、`resources.assets`、`globalgamemanagers.assets` 已用 `cmp` 与安装包逐字节核对一致。
- 关卡来自 `Data/Raw/aa/iOS/` 下的 Addressables bundle（colony-flow 为 35 包），用 UnityPy 读取。
- 符号索引来自 IL2CPP 元数据，放在 `data/original-symbols/`；原生地址用元数据 token 到 `methodPointers` 的映射和 dyld chained fixups 解码得到（`tools/reverse/resolve_address.py`、`inspect_bin.py`）。
- 远程配置缓存（Firebase Remote Config）可在应用容器的 `Library/Application Support/Google/RemoteConfig/` 只读取得；这是 Mac 兼容版缓存，不代表 iPhone 当前配置。
- 用 Frida 附加 iPhone 进程曾失败（`Unable to attach`）。真机只负责截图和录像，代码证据来自 Mac 副本。

## 新查到的事实（读 colony-flow 文档得到）

- 主可执行文件 `cryptid=1`（加密范围 4 KiB）；游戏代码所在的 `UnityFramework` `cryptid=0`，可直接读取。所以代码逆向读 Framework，不需要先解密主程序。这**不证明**主程序可改字节后重签启动。
- Mac 副本与 iPhone 版本曾不同：Mac 为 1.1.59，iPhone 观察到 1.1.60。研究时 Mac 结论只能标"Mac 1.1.59 静态证据，不冒充手机 1.1.60 新观察"；两者差异需逐项核对，不能默认一致。
- 远程配置缓存同理：Mac 兼容版，不是 iPhone 当前配置。

## 待确认

- 这台 Mac 上的 App 是如何安装的：仓库文档里没有记录，需要用户补充。
- iPhone 与 Mac 版本差异的系统性核对方法：目前只有逐项对照，没有固化流程。

这两项没有确认前，写成"待确认"，不要推断。

## 步骤

1. 记录 `Info.plist` 的版本信息与安装路径，计算关键文件 SHA-256。
2. 复制到 `data/raw/`（只读）；对关键文件做 `cmp` 或 SHA 核对。
3. 用 `gktlab-replica-reverse` 导出元数据结构与方法地址。
4. 导出 Addressables、`resources.assets`、`level0` 等资源到 `data/extracted/`。
5. 写入 `data/manifest.json`。

## 参考脚本（在 colony-flow 的 `tools/reverse/`）

`dump_api.py`（元数据结构）、`resolve_address.py` 与 `inspect_bin.py`（原生地址与反汇编）、`probe_bundles.py`、`extract_textassets.py`、`dump_behaviours.py`（资源枚举）、`decrypt_level.py`（关卡解密，AES-128-CBC + gzip，密钥从元数据字符串字面量取得）。新项目先复制思路，不要直接假设同一算法。
