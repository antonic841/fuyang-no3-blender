# 阜阳市第三中学 · 三清路校区

[**下载全校模型 v11**](https://github.com/antonic841/fuyang-no3-blender/releases/download/v11.0/FY3-Campus-v11.blend)　·　[下载教学区基础版](https://github.com/antonic841/fuyang-no3-blender/raw/refs/heads/main/FY3-Teaching.blend)　·　[查看建模代码](build_school.py)

![从东南角看三中，教学楼、运动场和生活区在同一场景中](preview-campus.jpg)

从三清路南门进来，经过“踏實”景石和灰瓦门楼，沿树荫走到清颍楼。这个个人项目用 Blender 重建了三中的校园外观，楼体、连廊、树木和灯光都可以单独编辑。

| 选择 | 适合谁 | 包含内容 |
| --- | --- | --- |
| [全校版 v11](https://github.com/antonic841/fuyang-no3-blender/releases/tag/v11.0) · 约 198 MB | 想看完整校园或继续精修 | 4 个场景、93 台相机。含教学区、东西水池、清颍桥、食堂、公寓、运动场和书院 |
| [教学区基础版](FY3-Teaching.blend) · 约 24 MB | 想先试一试或研究建模方法 | 南门广场、清颍楼、8 栋五层教学楼、多层连廊和 30 个视角。附生成脚本与检查脚本 |

两个工程都可以直接打开，无需下载外部贴图、字体或插件。仓库的 **Code → Download ZIP** 和 `git clone` 包含教学区基础版。全校版请在 [Releases](https://github.com/antonic841/fuyang-no3-blender/releases) 的 **Assets** 下选择 `FY3-Campus-v11.blend`。

## 先看这几个角度

用 **Blender 5.3** 打开工程，在右上角切换场景，在时间轴输入帧号。按小键盘 `0` 切换相机视角，按 `F12` 渲染当前画面。每个帧号对应一处固定视角。

| 全校版场景 | 推荐帧号 |
| --- | --- |
| 全校 · 航拍与地面巡览 | 1 东南总览 · 10 清颍桥 · 12 西池木亭 · 21 运动场看台 · 28 暮色 |
| 实拍取景 · 南门四时对位 | 8 南门白天 · 27 黄昏 · 30 亮灯后的外门 |
| 阜阳三中 · 南门与九栋教学区 | 3 景石 · 9 门洞 · 16 高考竖幅 · 23–26 连廊 |
| 院落近景 · 通廊与雨夜 | 1 窗前 · 2 架空廊 · 3 爬山虎 · 28 雨夜 |

| 白天的灰砖门楼 | 夜里的清颍楼 |
| :---: | :---: |
| ![门楼金字与红幅](preview-gate.jpg) | ![从外门望向夜间亮灯的主楼](preview-evening.jpg) |

## 从代码生成教学区

```sh
git clone https://github.com/antonic841/fuyang-no3-blender.git
cd fuyang-no3-blender
blender --background --factory-startup --python-exit-code 1 --python build_school.py
blender --background build/fy3-teaching.blend --python-exit-code 1 --python check_school.py
```

- 在 Windows 上，如果找不到 `blender`，可在 PowerShell 里将命令开头的 `blender` 换成 `& "C:\Program Files\Blender Foundation\Blender 5.3\blender.exe"`。
- 生成招牌需本机中文字体。可用环境变量 `FY3_FONT` 指定支持简繁汉字的 TTF、OTF 或 TTC 文件。字体会影响招牌字形。
- 输出为 `build/fy3-teaching.blend`，已存在时会停止，避免覆盖。检查脚本核对楼层、教室外壳、楼梯、连廊和预留庭院，最后显示 `OK`。
- 生成脚本对应教学区基础版。全校版后续扩建与逐区调整保存在可编辑的 `.blend` 工程中。修改共享网格会影响多个场景，建议先另存副本。

## 还原范围

本项目依据手绘布局、现场照片和航拍估算比例。参考资料包括[设计单位项目页](https://www.zradi.com/product/155.html)、[新闻影像](https://www.bjnews.com.cn/detail/173952933119613.html)和 Esri World Imagery。工程不附原始照片和视频。

部分远景、标语和被遮挡的立面为推测。校门、屋顶文字和绿植呈现了不同时期的样貌。作品与学校无隶属关系，不用于实地导航、测绘或施工。如要反馈位置或比例，请在 [Issues](https://github.com/antonic841/fuyang-no3-blender/issues) 里注明版本、场景和帧号。

## 使用许可

- 原创建模和检查代码使用 [MIT 许可](LICENSE)。
- 原创模型和渲染图使用 [CC BY 4.0 国际许可](https://creativecommons.org/licenses/by/4.0/deed.zh-hans)。允许分享、改编和商业使用。请注明作者、作品来源、许可链接和所做的改动。此许可仅涵盖作者有权许可的内容，不包括第三方名称标识、字体文件和参考影像等权利。

署名示例

> [《阜阳市第三中学 · 三清路校区》](https://github.com/antonic841/fuyang-no3-blender) · antonic841 · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) · 已修改灯光。

