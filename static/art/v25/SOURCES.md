# 伴屿 2.5 资源来源

## 运行时依赖

- Phaser 3.90.0。使用 npm 正式发布包 `phaser@3.90.0` 的 `dist/phaser.min.js`，提取前按 npm 发布记录核对 SHA-512。项目内保留 [MIT 授权文本](../../vendor/phaser.LICENSE.md)。[Phaser 3.90.0 发布页](https://www.phaser.io/download/release/v3.90.0)

## 美术制作记录

WebP 由内置 ImageGen 为伴屿生成。环境与封面压缩为有损 WebP，独立道具原图按六宫格切分、移除洋红键色后保留 alpha。两套衣装的替代配色由本地后处理得到。下表记录生成提示词的场景要求。引用的商业游戏只作为项目的质量和操作参考。

| 项目文件 | 生成提示词的场景要求 |
| --- | --- |
| `cover.webp` | 3:2 原创海岸微缩封面。左半是安静深青海面，右半布置青瓦渔屋、金色瞭望塔和背向镜头的剑士及术师。斜俯视、金色夕照、岩岸和野花。无文字及标志。 |
| `court.webp` | 3:2 固定约 65° 俯视。海崖和层叠石墙围住草地小径，树与岩石沿上缘及左缘，中央保留开阔可走地面。无建筑及角色。 |
| `ruins.webp` | 3:2 固定约 60° 俯视。蓝灰石砖广场、地面罗盘刻纹、四周残墙和琥珀色火把。战斗区开阔，中央无道具。 |
| `rampart.webp` | 3:2 固定约 60° 俯视。蓝绿色海浪环绕草地要塞，边缘有风化海墙和拱门，内场留出守卫水晶的开阔路径。 |
| `cottage`、`lodge`、`turret`、`warden`、`mystic`、`golem` | 洋红色键底 3×2 道具图集。青瓦石屋、金瓦旅舍、弩塔、青衣海岸剑士、斗篷持杖术师及琥珀裂隙石傀儡。统一斜俯角和材质。 |
| `sprout`、`bloom`、`crystal`、`runner`、`grunt`、`guard` | 同规范图集。幼苗、成熟黄色及紫色花朵、水晶柱、敏捷蓝灰岩兽、红褐岩怪、披苔岩石卫士。 |
| `pond`、`bridge-broken`、`bridge-fixed`、`empty-plot`、`grove`、`waystone` | 同规范图集。渔池与左侧木码头、横向断桥、修复木桥、空花圃、林木簇、风化路标。 |
| `warden-walk.webp`、`warden-alt-walk.webp`、`mystic-walk.webp`、`mystic-alt-walk.webp` | 以内置 ImageGen 参考原剑士与术师，生成两行四列洋红键色步行动作图集。统一朝右斜俯视、服装和持械侧，每人四帧，交替落脚及提膝过渡。切分后按躯干与落脚点对齐并派生替代配色。 |

## 音效

以下音效按创作者标注以 [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/) 分发。通过公开镜像下载后，核对了 OggS 容器标记和镜像来源清单记录的 SHA-256。[音效镜像与校验清单](https://github.com/euuuuuuan/moonshard-warden-public/blob/main/CREDITS.md)

| 本地文件 | 原始文件 | 创作者与原始发布 |
| --- | --- | --- |
| `attack.ogg` | `blade_01.ogg` | rubberduck · [80 CC0 RPG SFX](https://opengameart.org/node/86018) |
| `skill.ogg` | `spell_01.ogg` | rubberduck · [80 CC0 RPG SFX](https://opengameart.org/node/86018) |
| `dash.ogg` | `phaserUp3.ogg` | Kenney · [Digital Audio](https://kenney.nl/assets/digital-audio) |
| `hit.ogg` | `impactMetal_heavy_001.ogg` | Kenney · [Impact Sounds](https://kenney.nl/assets/impact-sounds) |
| `blast.ogg` | `impactMining_002.ogg` | Kenney · [Impact Sounds](https://kenney.nl/assets/impact-sounds) |

## 3.0 派生资产
`tools/art30.py` 对原有 warden-alt 进行剑刃遮罩、合成原创弓形及派生姿态图集；四种房间背景来自原 ruins 的再配色与新增纹样；角色头像裁切自已有角色；技能与装备图标采用本地原创矢量图形栅格化。无新增外部素材。原授权记录保留。

## 3.9 派生资产
`tools/art39.py`：四套日常角色和四张步行图集由原始角色图片局部遮罩、像素修补与碎片清理生成；`court39`、`world39-forest`、`world39-mountain` 来自原 court 草地纹理、grove 及程序绘制路径/点缀；`campfire39` 为原创 SVG 栅格化。无新增外部素材或外部授权依赖。原资源继续保留。
