# 取包：Android

状态：**根据 marble-sort 项目已有证据整理，取包来源与获取方式的细节待确认**。

## 已有证据（marble-sort，包名 `com.microdose.balljam`）

- Unity 6000.3.16f1，IL2CPP。
- 本机保存了 Google Play 的 split/base 安装包；对 `libil2cpp.so`、`libunity.so`、`global-metadata.dat`、`data.unity3d` 重算 SHA-256，与研究镜像一致，并留有收据。
- 原生分析用 Cpp2IL 生成占位 DLL，只提供类型、方法名和定位，**空方法体不当作实现**；方法体依据 ELF `PT_LOAD` 映射虚拟地址到文件偏移，用 Capstone 反汇编。
- 玩法验证在模拟器上进行，不涉及真机。

## 待确认

- split 包是怎么从设备或商店取出来的。
- 模拟器型号与镜像版本。

## 步骤

1. 取得 base 与各 split，记录文件清单与 SHA-256。
2. 核对 `lib/<abi>/` 下关键 so 的 SHA，与研究镜像比较。
3. 导出元数据与方法索引，原生方法按地址反汇编。
4. 资源导出到 `data/extracted/`，manifest 记录工具及版本。
5. 玩法证据以模拟器实际操作为准，设备分组标 `android-emulator`。
