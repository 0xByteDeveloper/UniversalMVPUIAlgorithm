# DEV INFO — GlobalInfos Raporu

**Analiz edilen repo: 7,221** · shard: 4 · GlobalInfos.json: 419 KB

> Amaç: `UniversalMVPUIAlgorithm` (tespit edici) ve `MVP_GOD_SSS_TIER_IMGUI_UI_EDITOR` (menü yapıcı) artık bu evrenle besleniyor — ImGui ile ilgili her şey tespit edilebilir durumda, GERÇEK KAYNAK KOD dahil.

## Widget olasılık evreni (ilk 40)

| Widget | Kullanım | Repo | Olasılık |
|---|---:|---:|---:|
| `Text` | 68,810 | 4,840 | 7.77% |
| `GetIO` | 50,807 | 6,175 | 5.74% |
| `SameLine` | 44,492 | 4,045 | 5.02% |
| `Button` | 40,005 | 4,521 | 4.52% |
| `Checkbox` | 28,478 | 3,424 | 3.22% |
| `End` | 27,021 | 5,754 | 3.05% |
| `Begin` | 25,800 | 5,781 | 2.91% |
| `PushStyleColor` | 15,814 | 1,897 | 1.79% |
| `ShowDemoWindow` | 15,675 | 2,230 | 1.77% |
| `SliderFloat` | 15,336 | 2,779 | 1.73% |
| `Render` | 13,894 | 5,662 | 1.57% |
| `NewFrame` | 13,328 | 5,676 | 1.50% |
| `CreateContext` | 12,842 | 5,538 | 1.45% |
| `GetDrawData` | 12,814 | 5,556 | 1.45% |
| `GetStyle` | 12,560 | 3,425 | 1.42% |
| `Separator` | 12,472 | 2,331 | 1.41% |
| `DestroyContext` | 12,063 | 4,972 | 1.36% |
| `MenuItem` | 10,730 | 1,283 | 1.21% |
| `PushFont` | 10,636 | 2,143 | 1.20% |
| `StyleColorsDark` | 10,605 | 4,039 | 1.20% |
| `TextColored` | 10,042 | 1,303 | 1.13% |
| `Spacing` | 9,947 | 1,181 | 1.12% |
| `PopStyleColor` | 9,365 | 1,879 | 1.06% |
| `ColorEdit3` | 8,388 | 1,828 | 0.95% |
| `GetWindowDrawList` | 7,851 | 1,749 | 0.89% |
| `TextUnformatted` | 7,776 | 1,467 | 0.88% |
| `TextDisabled` | 7,658 | 946 | 0.86% |
| `PushStyleVar` | 7,487 | 1,703 | 0.85% |
| `CalcTextSize` | 7,002 | 1,473 | 0.79% |
| `PushID` | 6,879 | 1,481 | 0.78% |
| `SetNextItemWidth` | 6,864 | 1,152 | 0.78% |
| `PopID` | 6,759 | 1,472 | 0.76% |
| `GetContentRegionAvail` | 6,712 | 1,575 | 0.76% |
| `IsItemHovered` | 6,661 | 1,456 | 0.75% |
| `EndChild` | 6,446 | 1,821 | 0.73% |
| `BeginChild` | 6,423 | 1,823 | 0.73% |
| `SetNextWindowSize` | 6,409 | 3,064 | 0.72% |
| `GetColorU32` | 6,399 | 790 | 0.72% |
| `TableSetupColumn` | 6,201 | 804 | 0.70% |
| `SetNextWindowPos` | 6,082 | 2,790 | 0.69% |

## Form tipi dağılımı

- **multi_window**: 3276 repo
- **popup**: 1184 repo
- **menubar**: 1045 repo
- **table**: 939 repo
- **child_tree**: 784 repo
- **tabbed**: 565 repo
- **listbox**: 195 repo

## Tema evreni (en sık RGB değerleri)

| ImGuiCol slotu | En sık değerler (RGB × repo sayısı) |
|---|---|
| `WindowBg` | (0.0,0.0,0.0)×99, (0.06,0.06,0.06)×71, (0.1,0.1,0.1)×68 |
| `FrameBg` | (0.05,0.05,0.05)×29, (0.1,0.09,0.12)×25, (1.0,1.0,1.0)×24 |
| `Text` | (1.0,1.0,1.0)×222, (255.0,255.0,255.0)×41, (0.9,0.9,0.9)×39 |
| `FrameBgHovered` | (0.26,0.59,0.98)×36, (0.19,0.19,0.19)×31, (0.24,0.23,0.29)×28 |
| `Border` | (0.0,0.0,0.0)×69, (0.43,0.43,0.5)×65, (0.19,0.19,0.19)×26 |
| `TitleBgActive` | (0.0,0.0,0.0)×44, (0.07,0.07,0.09)×34, (0.06,0.06,0.06)×32 |
| `ChildBg` | (0.0,0.0,0.0)×203, (1.0,1.0,1.0)×30, (49.0,49.0,49.0)×20 |
| `FrameBgActive` | (0.26,0.59,0.98)×36, (0.2,0.22,0.23)×32, (0.56,0.56,0.58)×29 |
| `TitleBg` | (0.0,0.0,0.0)×64, (0.04,0.04,0.04)×45, (0.1,0.09,0.12)×27 |
| `Button` | (31.0,30.0,31.0)×24, (0.2,0.2,0.2)×20, (0.0,0.0,0.0)×16 |
| `PopupBg` | (0.08,0.08,0.08)×96, (0.19,0.19,0.19)×31, (0.07,0.07,0.09)×26 |
| `CheckMark` | (0.26,0.59,0.98)×38, (0.9,0.9,0.9)×31, (0.33,0.67,0.86)×27 |
| `TextDisabled` | (0.5,0.5,0.5)×147, (0.6,0.6,0.6)×51, (0.24,0.23,0.29)×30 |
| `BorderShadow` | (0.0,0.0,0.0)×388, (0.92,0.91,0.88)×30, (1.0,1.0,1.0)×16 |
| `SliderGrab` | (0.24,0.52,0.88)×32, (0.34,0.34,0.34)×32, (0.8,0.8,0.83)×27 |
| `TitleBgCollapsed` | (0.0,0.0,0.0)×179, (1.0,0.98,0.95)×31, (0.4,0.4,0.8)×19 |
| `ScrollbarBg` | (0.02,0.02,0.02)×107, (0.0,0.0,0.0)×40, (0.05,0.05,0.05)×33 |
| `ButtonHovered` | (41.0,40.0,41.0)×13, (0.26,0.59,0.98)×10, (0.3,0.3,0.3)×8 |
| `ScrollbarGrab` | (0.31,0.31,0.31)×80, (0.34,0.34,0.34)×32, (0.8,0.8,0.83)×28 |
| `MenuBarBg` | (0.14,0.14,0.14)×99, (0.1,0.09,0.12)×29, (0.15,0.18,0.22)×19 |
| `ScrollbarGrabHovered` | (0.41,0.41,0.41)×74, (0.4,0.4,0.4)×35, (0.56,0.56,0.58)×28 |
| `ScrollbarGrabActive` | (0.51,0.51,0.51)×82, (0.56,0.56,0.56)×44, (0.06,0.05,0.07)×28 |
| `ButtonActive` | (31.0,30.0,31.0)×12, (0.0,0.0,0.0)×12, (0.06,0.53,0.98)×10 |
| `Header` | (0.0,0.0,0.0)×20, (0.2,0.2,0.2)×12, (0.26,0.59,0.98)×9 |

## Animasyon kütüphanesi

- Easing fonksiyonu tanımı: **1035 benzersiz isim**, 2,072 kez
- `Lerp` ×96
- `releaseMonitor` ×76
- `release` ×59
- `lerp` ×56
- `Release` ×51
- `LerpTable` ×35
- `ImLerpU32` ×32
- `EaseOutQuad` ×24
- `SafeRelease` ×22
- `smoothstep` ×19
- `Animate` ×19
- `ImLerp` ×18
- `releaseCursor` ×16
- `CHScopeReleased` ×14
- `LerpColor` ×14
- `EaseOutCubic` ×13
- `animate` ×13
- `interpolate` ×12
- `FastColorLerp` ×12
- `ImInvLerp` ×11
- `Anim` ×11
- `ease` ×11
- `IsAnimated` ×10
- `stbtt__ray_intersect_bezier` ×10
- `fill_between` ×10
- `EaseOut` ×9
- `Smooth` ×9
- `Ease` ×8
- `IsKeyReleased` ×8
- `IsMouseReleased` ×8

- Sürücü istatistikleri: {'lerp': 1811, 'time': 2079, 'pulse': 188, 'val_anim': 58}

## Backend / hook / lisans matrisi

| Kategori | En sık |
|---|---|
| backend | `imgui_impl_opengl3` ×2949 |
| backend | `imgui_impl_glfw` ×2225 |
| backend | `imgui_impl_win32` ×1726 |
| backend | `imgui_impl_dx11` ×1166 |
| backend | `imgui_impl_opengl2` ×816 |
| backend | `imgui_impl_dx9` ×764 |
| backend | `imgui_impl_allegro5` ×741 |
| backend | `imgui_impl_sdl2` ×656 |
| backend | `imgui_impl_sdl3` ×576 |
| backend | `imgui_impl_sdl` ×409 |
| hook | `WndProc(` ×1488 |
| hook | `ID3D11Device` ×1312 |
| hook | `IDXGISwapChain` ×1261 |
| hook | `d3d11` ×1149 |
| hook | `d3d9` ×755 |
| hook | `WS_EX_LAYERED` ×280 |
| hook | `d3d12` ×207 |
| hook | `swapChain` ×182 |
| hook | `WS_EX_TRANSPARENT` ×178 |
| hook | `SwapChain` ×173 |
| hook | `IDirect3DDevice9` ×162 |
| hook | `MH_CreateHook` ×109 |
| lisans/loader | `KeyAuth` ×22 |
| lisans/loader | `keyauth` ×18 |
| lisans/loader | `hwid` ×14 |
| lisans/loader | `HWID` ×10 |
| lisans/loader | `license key` ×9 |
| lisans/loader | `authenticate` ×5 |
| lisans/loader | `Lisans` ×2 |
| lisans/loader | `lisans` ×2 |
| lisans/loader | `GetMachineGuid` ×1 |
| lisans/loader | `KEYAUTH` ×1 |

## unknown_object evreni (yeni öğrenilecek yüzey, kod dahil)

- `SetCursorPosX` ×3196 (921 repo)
- `PushItemWidth` ×2783 (875 repo)
- `PopItemWidth` ×2257 (773 repo)
- `GetCurrentWindow` ×2141 (597 repo)
- `NextColumn` ×1916 (426 repo)
- `SetCursorPosY` ×1841 (674 repo)
- `NewLine` ×1790 (484 repo)
- `GetFrameHeight` ×1702 (630 repo)
- `GetTextLineHeight` ×1493 (556 repo)
- `SetMouseCursor` ×1327 (407 repo)
- `AlignTextToFramePadding` ×1189 (433 repo)
- `ItemAdd` ×912 (320 repo)
- `ButtonBehavior` ×879 (239 repo)
- `ItemSize` ×868 (310 repo)
- `GetMouseCursor` ×844 (653 repo)
- `GetTextLineHeightWithSpacing` ×825 (440 repo)
- `GetScrollY` ×693 (474 repo)
- `DockBuilderDockWindow` ×676 (178 repo)
- `GetScrollMaxY` ×597 (446 repo)
- `GetFrameHeightWithSpacing` ×565 (361 repo)
- `ColorButton` ×501 (264 repo)
- `FindRenderedTextEnd` ×453 (163 repo)
- `DockBuilderSplitNode` ×421 (169 repo)
- `KeepAliveID` ×409 (97 repo)
- `GetOverlayDrawList` ×408 (36 repo)
- `ShowTestWindow` ×390 (89 repo)
- `TreeNodeV` ×379 (87 repo)
- `TreeNodeExV` ×378 (86 repo)
- `Shortcut` ×376 (102 repo)
- `GetStateStorage` ×361 (175 repo)
- `CalcItemSize` ×346 (174 repo)
- `Value` ×345 (84 repo)
- `CaptureMouseFromApp` ×316 (77 repo)
- `SeparatorEx` ×309 (149 repo)
- `RenderFrame` ×304 (144 repo)
- `FindWindowByName` ×303 (162 repo)
- `ArrowButtonEx` ×293 (106 repo)
- `GetScrollX` ×291 (203 repo)
- `Spring` ×274 (22 repo)
- `SetNextFrameWantCaptureMouse` ×267 (95 repo)
