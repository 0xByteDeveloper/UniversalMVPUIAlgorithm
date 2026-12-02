# DEV INFO — GlobalInfos Raporu (v3.0)

**Analiz edilen repo: 50,006** · v3 derin çıkarımlı: 8,639 · GlobalInfos.json: 4498 KB

> v3.0 — i4MGUILoader derinlik standardı: her repo artık referans
> proje gibi çıkarılıyor — tema/buton/font/sidebar dosyalarının
> TAM KAYNAĞI (full_code) + fonksiyonların TAM GÖVDESİ. Derleme ve
> Showcase görevi kaldırıldı (kullanıcı emri) — tek hat: kaynak kod.

## Dürüst geriye dönük hata analizi (v2 → v3)

| Ölçüm | v2 (eski, i4MGUI dışı) | v3 (yeni standart) |
|---|---|---|
| TAM KAYNAK (full_code) sahibi repo | 0 / 42,583 | 2,175 |
| kod parçası ortanca uzunluk | 313 char | TAM GOVDE (400 satıra kadar) |
| kod parçası p95 | 1781 char | tam dosya 65.536 char'a kadar |
| theme_systems yanlış pozitif | %63.9 (stb/lexer junk) | kanıt zorunlu (govde ImGui stil kodu) |
| isimli fantazi tema (galaxy/nebula/rune/stargate) | galaxy 0, nebula 0, stargate 0, starfield 0, rune 4, neon 14 | tam kaynak arşivinde aranır |
| animasyonlu buton işareti | yok | 94 kayıt |

TAM KAYNAK arşivi: **3,944 dosya / 135.0 MB** kaynak kod — v3 shard'larında.

- **sidebar_components**: 1,730 dosya, 54.4 MB tam kaynak
- **theme_systems**: 1,229 dosya, 37.4 MB tam kaynak
- **button_themes**: 878 dosya, 40.3 MB tam kaynak
- **font_effects**: 82 dosya, 2.2 MB tam kaynak
- **menu_variants**: 25 dosya, 0.8 MB tam kaynak

## Widget olasılık evreni (ilk 40)

| Widget | Kullanım | Repo | Olasılık |
|---|---:|---:|---:|
| `Text` | 1,474,958 | 35,315 | 9.71% |
| `GetIO` | 1,277,963 | 40,913 | 8.42% |
| `Button` | 763,807 | 34,490 | 5.03% |
| `Checkbox` | 749,423 | 30,766 | 4.94% |
| `SameLine` | 702,853 | 32,648 | 4.63% |
| `End` | 640,034 | 38,609 | 4.21% |
| `Begin` | 631,860 | 38,861 | 4.16% |
| `ShowDemoWindow` | 529,088 | 20,641 | 3.48% |
| `SliderFloat` | 358,366 | 27,840 | 2.36% |
| `Render` | 329,919 | 37,812 | 2.17% |
| `NewFrame` | 308,899 | 37,579 | 2.03% |
| `CreateContext` | 295,120 | 35,733 | 1.94% |
| `GetDrawData` | 292,290 | 36,562 | 1.92% |
| `PushFont` | 287,507 | 22,794 | 1.89% |
| `DestroyContext` | 278,028 | 30,890 | 1.83% |
| `ColorEdit3` | 276,025 | 20,723 | 1.82% |
| `StyleColorsDark` | 272,855 | 27,199 | 1.80% |
| `GetStyle` | 200,645 | 28,250 | 1.32% |
| `StyleColorsLight` | 171,823 | 13,034 | 1.13% |
| `PushStyleColor` | 160,066 | 14,244 | 1.05% |
| `IsKeyPressed` | 130,278 | 19,180 | 0.86% |
| `Separator` | 121,353 | 15,671 | 0.80% |
| `IsItemHovered` | 103,618 | 12,132 | 0.68% |
| `PopStyleColor` | 96,742 | 13,905 | 0.64% |
| `StyleColorsClassic` | 92,946 | 15,643 | 0.61% |
| `PushStyleVar` | 92,846 | 13,520 | 0.61% |
| `Spacing` | 92,576 | 8,332 | 0.61% |
| `TextUnformatted` | 91,056 | 10,414 | 0.60% |
| `MenuItem` | 90,611 | 7,682 | 0.60% |
| `PushID` | 89,797 | 11,939 | 0.59% |
| `PopID` | 87,151 | 11,727 | 0.57% |
| `TextColored` | 83,978 | 7,419 | 0.55% |
| `GetWindowDrawList` | 83,138 | 12,770 | 0.55% |
| `CalcTextSize` | 79,625 | 11,697 | 0.52% |
| `GetColorU32` | 71,154 | 7,933 | 0.47% |
| `SetNextWindowSize` | 69,480 | 18,306 | 0.46% |
| `GetContentRegionAvail` | 69,083 | 10,347 | 0.45% |
| `GetPlatformIO` | 68,335 | 7,175 | 0.45% |
| `SetTooltip` | 66,060 | 5,835 | 0.44% |
| `BeginChild` | 65,674 | 12,642 | 0.43% |

## Form tipi dağılımı

- **multi_window**: 29646 repo
- **popup**: 10319 repo
- **child_tree**: 6617 repo
- **menubar**: 5777 repo
- **table**: 5692 repo
- **tabbed**: 4612 repo
- **listbox**: 2136 repo

## Tema evreni (en sık RGB değerleri)

| ImGuiCol slotu | En sık değerler (RGB × repo sayısı) |
|---|---|
| `WindowBg` | (0.1,0.1,0.1)×549, (0.0,0.0,0.0)×537, (0.06,0.06,0.06)×454 |
| `FrameBg` | (0.1,0.09,0.12)×363, (0.05,0.05,0.05)×192, (0.25,0.25,0.25)×173 |
| `Border` | (0.0,0.0,0.0)×659, (0.43,0.43,0.5)×525, (0.8,0.8,0.83)×318 |
| `Text` | (1.0,1.0,1.0)×1578, (0.8,0.8,0.83)×406, (0.9,0.9,0.9)×286 |
| `FrameBgHovered` | (0.24,0.23,0.29)×391, (0.19,0.19,0.19)×298, (0.26,0.59,0.98)×245 |
| `FrameBgActive` | (0.56,0.56,0.58)×388, (0.2,0.22,0.23)×277, (0.26,0.59,0.98)×250 |
| `TitleBgActive` | (0.07,0.07,0.09)×374, (0.06,0.06,0.06)×275, (0.0,0.0,0.0)×222 |
| `TitleBg` | (0.0,0.0,0.0)×477, (0.04,0.04,0.04)×436, (0.1,0.09,0.12)×374 |
| `ChildBg` | (0.0,0.0,0.0)×1407, (1.0,1.0,1.0)×209, (0.07,0.07,0.09)×111 |
| `BorderShadow` | (0.0,0.0,0.0)×2936, (0.92,0.91,0.88)×566, (1.0,1.0,1.0)×154 |
| `TextDisabled` | (0.5,0.5,0.5)×1177, (0.24,0.23,0.29)×578, (0.6,0.6,0.6)×414 |
| `PopupBg` | (0.08,0.08,0.08)×872, (0.07,0.07,0.09)×488, (0.19,0.19,0.19)×272 |
| `TitleBgCollapsed` | (0.0,0.0,0.0)×1491, (1.0,0.98,0.95)×486, (0.2,0.22,0.27)×148 |
| `CheckMark` | (0.8,0.8,0.83)×329, (0.26,0.59,0.98)×248, (0.33,0.67,0.86)×247 |
| `ScrollbarBg` | (0.02,0.02,0.02)×852, (0.1,0.09,0.12)×412, (0.05,0.05,0.05)×349 |
| `SliderGrab` | (0.8,0.8,0.83)×308, (0.34,0.34,0.34)×291, (0.24,0.52,0.88)×222 |
| `ScrollbarGrab` | (0.31,0.31,0.31)×663, (0.8,0.8,0.83)×435, (0.34,0.34,0.34)×295 |
| `MenuBarBg` | (0.14,0.14,0.14)×837, (0.1,0.09,0.12)×397, (0.11,0.11,0.11)×165 |
| `ScrollbarGrabHovered` | (0.41,0.41,0.41)×690, (0.56,0.56,0.58)×429, (0.4,0.4,0.4)×301 |
| `ScrollbarGrabActive` | (0.51,0.51,0.51)×719, (0.06,0.05,0.07)×429, (0.56,0.56,0.56)×332 |
| `Button` | (0.47,0.77,0.83)×135, (31.0,30.0,31.0)×123, (0.0,0.0,0.0)×113 |
| `ButtonHovered` | (0.59,0.22,0.48)×64, (41.0,40.0,41.0)×59, (0.0,0.0,0.0)×48 |
| `ButtonActive` | (41.0,40.0,41.0)×73, (0.0,0.0,0.0)×61, (0.06,0.53,0.98)×54 |
| `SliderGrabActive` | (0.06,0.05,0.07)×105, (0.92,0.18,0.29)×90, (0.4,0.4,0.7)×83 |

## Animasyon kütüphanesi

- Easing fonksiyonu tanımı: **968 benzersiz isim**, 6,014 kez
- `ImProjectOnCubicBezier` ×427
- `ImCubicBezierLineIntersect` ×427
- `ImCubicBezierFixedStep` ×427
- `LerpTable` ×239
- `ImCubicBezierBoundingRect` ×223
- `ImLerpU32` ×207
- `CL_LerpPoint` ×168
- `stbtt__ray_intersect_bezier` ×138
- `cubic_bezier_project_point` ×130
- `cubic_bezier_line_intersect` ×130
- `cubic_bezier_bounding_rect` ×130
- `cubic_bezier_split` ×130
- `FastColorLerp` ×112
- `AnimateLogo` ×103
- `EaseOutElastic` ×94
- `EaseOutQuint` ×88
- `lerp` ×80
- `LerpColormap` ×63
- `CL_LerpEntity` ×55
- `checkVisibleAndEvalutateAnimationIfNecessary` ×53
- `SdfAnimationKeyFrameEdit` ×53
- `cubic_bezier_fixed_step` ×52
- `Smooth` ×50
- `GetAnimationEvent` ×49
- `smooth_uv` ×44
- `EaseOutCubic` ×43
- `animateobjs` ×39
- `ImLerp` ×35
- `ease_damping` ×34
- `EaseOutBack` ×32

- Sürücü istatistikleri: {'lerp': 15548, 'time': 26359, 'pulse': 1511, 'val_anim': 392}

## İsimli tema sistemleri (i4 deseni — nebula/rune/galaxy...)

| Tema adı | Kullanım | Örnek kod |
|---|---:|---|
| `ApplyTweakedTheme` | 223 | var |
| `ApplyTheme` | 212 | var |
| `SetupImGuiStyle` | 206 | var |
| `renderSkinChangerWindow` | 181 | var |
| `ImGuiTheme_ImGuiColorsClassic` | 170 | var |
| `ImGuiTheme_ImGuiColorsDark` | 170 | var |
| `ImGuiTheme_ImGuiColorsLight` | 170 | var |
| `ImGuiTheme_MaterialFlat` | 170 | var |
| `ImGuiTheme_PhotoshopStyle` | 170 | var |
| `ImGuiTheme_GrayVariations` | 170 | var |
| `ImGuiTheme_GrayVariations_Darker` | 170 | var |
| `ImGuiTheme_MicrosoftStyle` | 170 | var |
| `ImGuiTheme_Cherry` | 170 | var |
| `ImGuiTheme_LightRounded` | 170 | var |
| `ImGuiTheme_SoDark_AccentBlue` | 170 | var |
| `ImGuiTheme_SoDark_AccentYellow` | 170 | var |
| `ImGuiTheme_SoDark_AccentRed` | 170 | var |
| `ImGuiTheme_BlackIsBlack` | 170 | var |
| `ImGuiTheme_WhiteIsWhite` | 170 | var |
| `ImGuiTheme_Count` | 170 | var |
| `ImGuiTheme_Darcula` | 169 | var |
| `ImGuiTheme_DarculaDarker` | 169 | var |
| `convert_style_var` | 147 | var |
| `ApplyStyle` | 143 | var |
| `Dark` | 132 | var |
| `Light` | 127 | var |
| `PushTweakedTheme` | 107 | var |
| `py_init_module_imgui_command_palette` | 107 | var |
| `SetupDefaultImGuiStyle` | 106 | var |
| `convert_style_col` | 104 | var |
| `updateWindowStyles` | 90 | var |
| `applyTheme` | 87 | var |
| `applyDarkTheme` | 85 | var |
| `applyLightTheme` | 84 | var |
| `applyDreamcastTheme` | 83 | var |
| `demo_themes` | 83 | var |
| `UnionPalette` | 82 | var |
| `BlendPalettes` | 82 | var |
| `applyHighContrastTheme` | 81 | var |
| `IsBorderlessStyle` | 80 | var |

## İsimli buton temaları (animasyon işaretli)

- `RadioButton` ×340 **[ANİME]**
- `ToggleButton` ×307 **[ANİME]**
- `ColormapButton` ×216
- `ColorButton` ×206 **[ANİME]**
- `WindowButton` ×201
- `StateButton` ×197
- `inToggleButton` ×188
- `inRadioButton` ×187
- `IconButton` ×178 **[ANİME]**
- `BtnSelector` ×118
- `OptionArrowButtons` ×112
- `OptionRadioButton` ×112
- `rlImGuiImageButton` ×111
- `rlImGuiImageButtonSize` ×109
- `SmallButton` ×104
- `ImageButtonFromAsset` ×101
- `ArrowButton` ×100 **[ANİME]**
- `InvisibleButton` ×98
- `Button3` ×93
- `TabItemButton` ×90
- `PrimaryButton` ×67 **[ANİME]**
- `CVarRadioButton` ×62
- `TabButton` ×52
- `color_button` ×51 **[ANİME]**
- `iconButton` ×48 **[ANİME]**
- `RadioButtonLabeled` ×47
- `ColorButton1` ×46
- `ColorButton2` ×46
- `ColorButton3` ×46
- `DangerButton` ×45 **[ANİME]**
- `VerticalToggleButton` ×44
- `SegmentedButtons` ×42
- `ButtonColored` ×40
- `AccentButton` ×39
- `CVarBtnSelector` ×39
- `renderAsButton` ×38 **[ANİME]**
- `CheckButton` ×36
- `SmallCheckButton` ×35
- `AlignedButton` ×33
- `big_button` ×33 **[ANİME]**

## Sidebar / ring / topbar bileşen evreni (v3)

- `SDLTest_DrawString` ×163
- `DrawString` ×160
- `InputString` ×146
- `SetString` ×138
- `ModernMenuSidebarEntry` ×132
- `InsertSidebarSearch` ×132
- `RemoveSidebarSearch` ×131
- `SetWString` ×82
- `RingAccessElimination` ×76
- `DrawAvatarPlaceholder` ×75
- `AddSidebarEntry` ×73
- `Draw_BigString` ×62
- `Draw_ColoredString3` ×62
- `String` ×60
- `ApplyFilteringOnFileList` ×60
- `Draw_SAlt_String` ×60
- `Draw_ColoredString` ×60
- `Randomizer_DrawKeyRing` ×56
- `Draw_Alt_String` ×54
- `IsMouseHoveringRect` ×53
- `Draw_SString` ×53
- `IsWindowAppearing` ×52
- `is_avatar` ×50
- `init_strings` ×50
- `draw_bionics_titlebar` ×49
- `show_mutations_titlebar` ×49
- `parseStringOption` ×49
- `Draw_SColoredStringBasic` ×49
- `Draw_String` ×48
- `SCR_GetClockStringWidth` ×47
- `print_string` ×45
- `ToString` ×45
- `Draw_SColoredAlphaString` ×45
- `ReplaceString` ×43
- `IsHoveringWindow` ×43
- `validateHexString` ×43
- `Draw_SColoredStringAligned` ×43
- `Draw_SStringAligned` ×43
- `BalanceLayoutSprings` ×40
- `AddLayoutSpring` ×40

## Custom widget evreni (ImDrawList ile çizen fonksiyonlar)

- `SetDrawlist` ×1320
- `SequencerAddDelButton` ×1029
- `DrawPoint` ×1008
- `CustomDraw` ×816
- `DrawGrid` ×760
- `DrawNode` ×755
- `DrawMiniMap` ×744
- `HandleConnections` ×743
- `DrawIcon` ×587
- `Draw` ×583
- `DrawBorder` ×488
- `ImDrawList_ChannelsGrow` ×487
- `ImDrawList_SwapChannels` ×487
- `ImDrawList_AddBezierWithArrows` ×487
- `ImDrawList_PolyFillScanFlood` ×485
- `ImDrawList_PathBezierOffset` ×485
- `ImDrawListSplitter_Grow` ×435
- `ImDrawListSplitter_SwapChannels` ×435
- `ImDrawList_SwapSplitter` ×424
- `AddTextVertical` ×311
- `AddTextCentered` ×225
- `draw` ×225
- `Init` ×217
- `DrawCardShadow` ×131
- `DrawAvatarPlaceholder` ×130
- `TransferDrawData` ×117
- `ImImpl_RenderDrawLists` ×116
- `drawButton` ×94
- `drawButtonDim` ×93
- `render` ×90
- `RenderPieSlice` ×89
- `Render` ×83
- `RenderMarkerCircle` ×74
- `RenderMarkerAsterisk` ×74
- `RenderMarkerGeneral` ×74
- `RenderMarkerCross` ×74
- `RenderMarkerPlus` ×73
- `RenderMarkerSquare` ×73
- `RenderMarkerRight` ×73
- `RenderMarkerDiamond` ×73
- `RenderMarkerLeft` ×73
- `RenderMarkerDown` ×73
- `RenderMarkerUp` ×73
- `DrawControls` ×70
- `DrawPath` ×70
- `RenderArrowsForVerticalBar` ×68
- `drawSegment` ×68
- `drawControlPoint` ×66
- `SetDrawList` ×62
- `ImDrawListAddRect` ×59

## Bileşen evreni (namespace/class)

- `ImGuiFreeType` ×15545
- `IMGUIZMO_NAMESPACE` ×1097
- `ImGradient` ×1057
- `ImCurveEdit` ×1055
- `ImSequencer` ×1030
- `ImZoomSlider` ×965
- `Menu` ×818
- `GraphEditor` ×743
- `internal` ×659
- `ImGuiEx` ×579
- `Widgets` ×560
- `NodeEditor` ×526
- `Drawing` ×518
- `ImGuizmo` ×503
- `SFML` ×501
- `ImCanvasDetails` ×487
- `Utilities` ×467
- `Detail` ×460
- `ImGuiCustom` ×380
- `FiveM` ×346
- `gui` ×324
- `IGFD` ×271
- `Hooks` ×260
- `menu` ×255
- `CBasePlayerController` ×234
- `C_BaseButton` ×231
- `CPlayer_MovementServices` ×229
- `Render` ×220
- `hooks` ×219
- `Client` ×214
- `KittyMemory` ×210
- `HelloImGui` ×203
- `Ship` ×200
- `UIWidgets` ×199
- `utils` ×196
- `Config` ×188
- `ImGuiTogglePresets` ×186
- `Memory` ×183
- `ESP` ×182
- `Utils` ×179

## Animasyon durum değişkenleri

- `clear_color_with_alpha` ×12187
- `alpha` ×4657
- `offsets_scale` ×3346
- `progress` ×2500
- `offset` ×2254
- `Alpha` ×1227
- `startOffset` ×1157
- `endOffset` ×1145
- `cursorOffset` ×1064
- `startFrameOffset` ×1031
- `LogSliderDeadzone` ×776
- `offsetX` ×736
- `offsetY` ×722
- `OffsetY` ×657
- `DisabledAlpha` ×655
- `BackupCurrLineTextBaseOffset` ×622
- `OffsetX` ×610
- `CursorAnim` ×540
- `BgAlphaVal` ×528
- `OffsetNorm` ×526
- `OffsetNormBeforeResize` ×519
- `NavWindowingHighlightAlpha` ×510
- `pulse` ×493
- `c_SelectionFadeOutDuration` ×486
- `m_Offset` ×481
- `CurrLineTextBaseOffset` ×451
- `fade` ×449
- `SliderCurrentAccum` ×443
- `BackupPrevLineTextBaseOffset` ×430
- `LossynessOffset` ×399

## Font efekti evreni

- `RenderText` ×567
- `DrawText` ×474
- `DrawStrokeText` ×211
- `RenderTextWrapped` ×151
- `RenderListTextWrapped` ×147
- `RenderLinkTextWrapped` ×126
- `DrawTextWithOutline` ×116
- `DrawTexture` ×102
- `Draw_TextureMode_f` ×97
- `Draw_TextBox` ×87
- `DrawNewText` ×86
- `Draw_2dAlphaTexture` ×68
- `Fonts` ×62
- `Font` ×61
- `DrawOutlinedText` ×61
- `RenderTextCentered` ×57
- `RenderTextOverlay` ×53
- `DrawText2` ×51
- `DrawText1` ×51
- `RenderTextRight` ×48

## Backend / hook / lisans matrisi

| Kategori | En sık |
|---|---|
| backend | `imgui_impl_opengl3` ×21299 |
| backend | `imgui_impl_win32` ×20295 |
| backend | `imgui_impl_glfw` ×19708 |
| backend | `imgui_impl_dx11` ×18298 |
| backend | `imgui_impl_dx9` ×16717 |
| backend | `imgui_impl_vulkan` ×14700 |
| backend | `imgui_impl_allegro5` ×14571 |
| backend | `imgui_impl_dx12` ×14509 |
| backend | `imgui_impl_dx10` ×14389 |
| backend | `imgui_impl_opengl2` ×14078 |
| hook | `ID3D11Device` ×20463 |
| hook | `IDXGISwapChain` ×19927 |
| hook | `WndProc(` ×19822 |
| hook | `d3d11` ×19003 |
| hook | `d3d9` ×17051 |
| hook | `d3d12` ×15281 |
| hook | `SwapChain` ×14367 |
| hook | `WS_EX_LAYERED` ×2179 |
| hook | `IDirect3DDevice9` ×2177 |
| hook | `WS_EX_TRANSPARENT` ×1767 |
| hook | `swapChain` ×1493 |
| hook | `MH_CreateHook` ×910 |
| lisans/loader | `hwid` ×219 |
| lisans/loader | `KeyAuth` ×186 |
| lisans/loader | `HWID` ×147 |
| lisans/loader | `keyauth` ×125 |
| lisans/loader | `authenticate` ×54 |
| lisans/loader | `license key` ×49 |
| lisans/loader | `GetHwid` ×9 |
| lisans/loader | `KEYAUTH` ×7 |
| lisans/loader | `lisans` ×5 |
| lisans/loader | `Lisans` ×4 |

## unknown_object evreni (yeni öğrenilecek yüzey, kod dahil)

- `PushItemWidth` ×46659 (9103 repo)
- `NextColumn` ×38741 (4384 repo)
- `PopItemWidth` ×36405 (8449 repo)
- `SetCursorPosX` ×32906 (6983 repo)
- `GetCurrentWindow` ×26597 (6394 repo)
- `Spring` ×21561 (606 repo)
- `NewLine` ×21210 (4164 repo)
- `GetMouseCursor` ×20965 (17663 repo)
- `GetFrameHeight` ×19416 (5200 repo)
- `ShowTestWindow` ×18099 (1786 repo)
- `SetCursorPosY` ×17920 (5217 repo)
- `MainSliderFloat` ×17785 (23 repo)
- `GetTextLineHeight` ×17226 (4880 repo)
- `AlignTextToFramePadding` ×16737 (3698 repo)
- `GetOverlayDrawList` ×12221 (729 repo)
- `SetMouseCursor` ×12021 (3812 repo)
- `GetTextLineHeightWithSpacing` ×11445 (4668 repo)
- `CaptureMouseFromApp` ×10627 (1871 repo)
- `ItemSize` ×9527 (2965 repo)
- `ItemAdd` ×8532 (2925 repo)
- `ButtonBehavior` ×8020 (2440 repo)
- `GetScrollY` ×7372 (3649 repo)
- `SetNextFrameWantCaptureMouse` ×7258 (1365 repo)
- `GetFrameHeightWithSpacing` ×6994 (3211 repo)
- `TreePush` ×6828 (1207 repo)
- `ColorButton` ×6631 (2839 repo)
- `MemAlloc` ×6105 (2139 repo)
- `BeginHorizontal` ×6096 (600 repo)
- `Value` ×5936 (996 repo)
- `EndHorizontal` ×5858 (600 repo)
- `MemFree` ×5271 (1611 repo)
- `TreeNodeV` ×5164 (805 repo)
- `TreeNodeExV` ×5120 (780 repo)
- `FindRenderedTextEnd` ×4710 (1453 repo)
- `GetScrollX` ×4679 (1918 repo)
- `GetScrollMaxY` ×4574 (2820 repo)
- `FindWindowByName` ×4498 (2467 repo)
- `ComboBox` ×4330 (25 repo)
- `DockBuilderDockWindow` ×4313 (1035 repo)
- `ClearActiveID` ×4277 (1901 repo)

## i4MGUILoader referans projesi — TAM tema seti (v3)

`reference_project` 16 dosyanın TAM KAYNAĞINI taşır:

- `i4MGUILoader/theme1/CustomButtons - Copy (2).h` — 40,145 char (button_themes)
- `i4MGUILoader/UI - Copy (5)textboxtheme2.cpp` — 38,066 char (theme_systems)
- `i4MGUILoader/Sidebar.cpp` — 56,338 char (sidebar_components)
- `i4MGUILoader/MenuTheme.h` — 2,175 char (theme_systems)
- `i4MGUILoader/GameList.cpp` — 47,479 char (sidebar_components)
- `i4MGUILoader/theme3/CustomButtons.h` — 53,099 char (button_themes)
- `i4MGUILoader/UI - Copy (5)thememenu.cpp` — 37,700 char (theme_systems)
- `i4MGUILoader/UI - Copy (5)thememenu2.cpp` — 37,759 char (theme_systems)
- `i4MGUILoader/UI - Copy (5)theme.cpp` — 27,095 char (theme_systems)
- `i4MGUILoader/UI - Copy (5)themebasit.cpp` — 22,215 char (theme_systems)
- `i4MGUILoader/UI - Copy (5)textboxtheme.cpp` — 35,410 char (theme_systems)
- `i4MGUILoader/TopBar.cpp` — 7,333 char (sidebar_components)
- `i4MGUILoader/DetailPanel.cpp` — 26,432 char (sidebar_components)
- `i4MGUILoader/theme2/CustomButtons.h` — 42,622 char (button_themes)
- `i4MGUILoader/UI - Copy (5)thememenu1.cpp` — 28,028 char (theme_systems)
- `i4MGUILoader/LogoLoader.cpp` — 9,669 char (sidebar_components)

Toplam: 511,565 char (~499 KB) — RenderRuneSacred / RenderStarFieldDeep / RenderGalacticNebula gövdeleri dahil.
