#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""DEV INFO MOTORU — korpusu kaynak koddan derin analizle INFO'ya cevirir.

Kullanici emri (DEV INFO sureci):
  "Kaynak kodunu analiz ediceksin, infosunu cikartacaksin; buldugun tum widget,
   form tipi, obje, obje eventi, animasyon, animasyonlu objeler, tema — ne var
   ne yok hepsinin infosunu cikartacaksin. Cikardigin info her seyi barindiracak:
   bilgi + islev + KAYNAK KOD DAHIL. ML gibi dev yapi AMA ML DEGIL — ML'den
   daha hizli deterministik algoritma."

Mimari (ML DEGIL — deterministik tek-gecis desen motoru):
  1. Korpus reposu tarball ile INDIR (codeload.github.com — API limiti YOK)
  2. Dosya secimi: imgui/menu/ui dosyalari oncelikli, vendor imgui cekirdegi SKIP
  3. TEK GECIS analiz: derlenmis regex tablolari (hiz: ~MB/ms)
     - WIDGET envanteri (tum ImGui API yuzeyi) + GERCEK KOD
     - OBJE EVENTLERI: if(ImGui::X(...)){...} handler bloklari + GERCEK KOD
     - ANIMASYON: easing/lerp/tween fonksiyonlari + suruculer (GetTime/DeltaTime)
       + animasyonlu objeler + GERCEK KOD
     - TEMA: Colors[...] paletleri + tema fonksiyonlari + fontlar + GERCEK KOD
     - FORM TIPLERI: pencere/tab/popup/child agaci -> form siniflandirma
     - BACKEND: dx9/dx11/dx12/gl/vulkan/sdl/glfw + hook'lar
     - OZEL OBJELER: custom widget siniflari (wrapper'lar) + GERCEK KOD
     - unknown_objectxN: tanimlanamayan her sey KODUYLA yakalanir
       ("algoritma disi hicbir sey kalmasin")
  4. INFO cikti: repos basina 1 satir JSON -> infos/shard_XXXXX.jsonl.gz (2000/shard)
  5. GlobalInfos: tum shardlardan olasilik evreni + kod kutuphanesi

Kullanim:
  python3 devinfo_extract.py [sure_saniye] [is_parcacigi]
"""
import gzip
import io
import json
import os
import re
import sys
import tarfile
import threading
import time
from concurrent.futures import ThreadPoolExecutor

import requests

ROOT = "/home/z/my-project/scripts"
INFOS_DIR = "/home/z/my-project/infos"
STATE_F = f"{ROOT}/devinfo_state.json"
CORPUS_F = f"{ROOT}/harvest_state.json"
TOKEN = (open(f"{ROOT}/.ghtoken").read().strip()
         if os.path.exists(f"{ROOT}/.ghtoken") else "")
UA = {"User-Agent": "mvp-god-devinfo-engine-v1"}

SHARD_REPOS = 2000          # shard basina repo
MAX_TARBALL = 45 * 1024 * 1024   # daha buyuk repo: API agaciyla dosya sec
MAX_FILE = 400 * 1024       # dosya basina analiz usti
MAX_FILES = 16              # repo basina en fazla dosya
LINE_CAP = 64               # kod parcasi ust siniri (satir)

# ------------------------------------------------------------------ #
#  TUM IMGUI API YUZEYI (1.70 - 1.93) — bilinen evren
#  burada olmayan her ImGui::X cagrisi unknown_objectxN olarak yakalanir
# ------------------------------------------------------------------ #
KNOWN = set("""Begin End EndChild IsWindowCollapsed IsWindowAppearing
BeginTabBar EndTabBar BeginTabItem EndTabItem TabItemButton SetTabItemSelected
BeginGroup EndGroup BeginPopup EndPopup BeginPopupModal BeginPopupContextItem
BeginPopupContextWindow BeginPopupContextVoid IsPopupOpen BeginTable EndTable
TableNextRow TableNextColumn TableSetColumnIndex TableSetupColumn
TableSetupScrollFreeze TableHeadersRow TableAngledHeadersRow TableGetSortSpecs
TableSetBgColor TableSetColumnWidth
TreeNodeEx TreePop TreeNode CollapsingHeader SetNextItemOpen
SetItemTooltip SetTooltip BeginTooltip EndTooltip
BeginListBox EndListBox BeginMenuBar EndMenuBar BeginMainMenuBar EndMainMenuBar
BeginCombo EndCombo BeginDisabled EndDisabled
BeginDragDropSource EndDragDropSource BeginDragDropTarget EndDragDropTarget
SetDragDropKnownPayload AcceptDragDropPayload GetDragDropPayload
PushClipRect PopClipRect PushID PopID PushStyleColor PopStyleColor
PushStyleVar PopStyleVar PushFont PopFont PushItemFlag PopItemFlag
PushButtonRepeat PopButtonRepeat PushTextWrapPos PopTextWrapPos PushAllowKeyboardFocus
GetStyleColorName GetStyleColorVec4 SetItemDefaultFocus SetKeyboardFocusHere
SetNextItemWidth SetItemAllowOverlap SeparatorText Separator SameLine Dummy
Spacing Indent Unindent Bullet BeginChild BeginChildFrame EndChildFrame
Button SmallButton InvisibleButton ImageButton ArrowButton
Checkbox RadioButton CheckboxFlags ProgressBar BulletText
Text TextUnformatted TextColored TextDisabled TextWrapped LabelText TextLink
PlotLines PlotHistogram Image ImageScaled ImageWithBg
Combo ListBox Selectable MenuItem
SliderFloat SliderFloat2 SliderFloat3 SliderFloat4 SliderAngle
SliderInt SliderInt2 SliderInt3 SliderInt4 SliderScalar SliderScalarN
VSliderFloat VSliderInt VSliderScalar
DragFloat DragFloat2 DragFloat3 DragFloat4 DragInt DragInt2 DragInt3 DragInt4
DragScalar DragScalarN
InputText InputTextMultiline InputTextWithHint
InputFloat InputFloat2 InputFloat3 InputFloat4 InputInt InputInt2 InputInt3
InputInt4 InputDouble InputScalar
ColorEdit3 ColorEdit4 ColorPicker3 ColorPicker4
SetScrollX SetScrollY SetScrollHereX SetScrollHereY SetScrollFromPosX
SetScrollFromPosY
SetWindowPos SetWindowSize SetWindowCollapsed SetWindowFocus SetWindowFontScale
SetNextWindowPos SetNextWindowSize SetNextWindowSizeConstraints
SetNextWindowContentSize SetNextWindowCollapsed SetNextWindowFocus
SetNextWindowBgAlpha SetNextWindowDockID SetNextWindowClass SetNextWindowScroll
SetWindowClipRectBeforeResize
GetWindowPos GetWindowSize GetWindowWidth GetWindowHeight GetCursorPos
GetCursorPosX GetCursorPosY GetCursorScreenPos SetCursorPos SetCursorScreenPos
GetCursorStartPos GetContentRegionAvail GetContentRegionMax
GetWindowContentRegionMin GetWindowContentRegionMax CalcItemWidth GetFontSize
GetFontTexUvWhitePixel GetColorU32 GetStyle GetIO GetFont GetDrawList GetTime
GetFrameCount GetBackgroundDrawList GetForegroundDrawList
IsItemHovered IsItemActive IsItemFocused IsItemClicked IsItemEdited
IsItemActivated IsItemDeactivated IsItemDeactivatedAfterEdit
IsItemToggledOpen IsItemToggledSelection IsAnyItemHovered IsAnyItemActive
IsAnyItemFocused IsItemVisible IsRectVisible IsRectVisibleNil
IsKeyDown IsKeyPressed IsKeyReleased IsKeyChordPressed
IsMouseDown IsMouseClicked IsMouseDoubleClicked IsMouseReleased
IsMouseDragging IsMouseHoveringRect IsMousePosValid IsMouseDoubleClicked
IsWindowHovered IsWindowFocused IsWindowDocked IsWindowHidden
GetMousePos GetMousePosOnOpeningCurrentPopup GetMouseDragDelta ResetMouseDragDelta
IsKeyDown IsKeyPressed IsMouseDragDelta IsAnyMouseDown IsAltDown IsCtrlDown IsShiftDown
DockSpace DockSpaceOverViewport SetWindowDock GetID
CreateContext DestroyContext GetCurrentContext SetCurrentContext Shutdown
NewFrame Render EndFrame GetDrawData GetMainViewport GetPlatformIO
UpdatePlatformWindows RenderPlatformWindowsDefault
ShowDemoWindow ShowMetricsWindow ShowDebugLogWindow ShowIDStackToolWindow
ShowStyleEditor ShowStyleSelector ShowFontSelector ShowUserGuide ShowAboutWindow
StyleColorsDark StyleColorsLight StyleColorsClassic StyleColorsAuto
BeginMenu EndMenu OpenPopup CloseCurrentPopup
CalcTextSize Columns SetColumnWidth SetColumnOffset GetColumnIndex
GetColumnsCount GetColumnOffset GetColumnWidth
GetItemRectMin GetItemRectMax GetItemRectSize GetWindowDrawList GetKeyIndex
GetKeyMods GetMousePosOnOpeningCurrentPopup
LogToClipboard LogToConsole LogToFile LogFinish LogButtons LogText
SetClipboardText GetClipboardText PushItemFlag
SetDragDropPayload EndDragDropTarget EndDragDropSource
TableGetColumnCount TableGetColumnName TableGetColumnIndex TableGetRowIndex
TableSetColumnEnabled TableHeader TableAngledHeadersHeader
ColorConvertRGBtoHSV ColorConvertHSVtoRGB ColorConvertU32ToFloat4
ColorConvertFloat4ToU32 GetGlyphRangesJapanese GetGlyphRangesChineseFull
GetGlyphRangesChineseSimplifiedCommon GetGlyphRangesKorean GetGlyphRangesCyrillic
GetGlyphRangesGreek GetGlyphRangesThai GetGlyphRangesVietnamese
GetItemID GetFocusID SetFocusID SetHoveredID SetActiveID
GetItemStatusFlags GetItemFlags SetNextWindowViewport GetWindowViewport
PushFocusScope PopFocusScope
ImLerp memalloc memfree GetAllocatorFunctions SetAllocatorFunctions
IsDragDropActive CalcListClipping LoadIniSettingsFromMemory SaveIniSettingsToMemory
MarkIniSettingsDirty DebugCheckVersionAndDataLayout""".split())

# isimden kategori — form tipi ve olasilik evreni icin
WIDGET_CAT = {}
for _w in ("Button SmallButton InvisibleButton ImageButton ArrowButton Checkbox "
           "RadioButton CheckboxFlags Combo ListBox Selectable MenuItem SliderFloat "
           "SliderFloat2 SliderFloat3 SliderFloat4 SliderAngle SliderInt SliderInt2 "
           "SliderInt3 SliderInt4 SliderScalar VSliderFloat VSliderInt VSliderScalar "
           "DragFloat DragFloat2 DragFloat3 DragFloat4 DragInt DragInt2 DragInt3 "
           "DragInt4 InputText InputTextMultiline InputTextWithHint InputFloat "
           "InputFloat2 InputFloat3 InputFloat4 InputInt InputInt2 InputInt3 InputInt4 "
           "InputDouble ColorEdit3 ColorEdit4 ColorPicker3 ColorPicker4 PlotLines "
           "PlotHistogram Image ProgressBar SliderScalarN DragScalarN InputScalar "
           "TextLink").split():
    WIDGET_CAT[_w] = "widget"
for _w in ("Begin BeginChild BeginTabBar BeginTabItem BeginPopup BeginPopupModal "
           "BeginPopupContextItem BeginPopupContextWindow BeginPopupContextVoid "
           "BeginListBox BeginMenuBar BeginMainMenuBar BeginTooltip BeginTable "
           "BeginGroup BeginDisabled BeginCombo DockSpace CollapsingHeader TreeNode "
           "TreeNodeEx").split():
    WIDGET_CAT[_w] = "container"
for _w in ("Text TextUnformatted TextColored TextDisabled TextWrapped LabelText "
           "BulletText Separator SeparatorText").split():
    WIDGET_CAT[_w] = "text"
for _w in ("SetNextWindowPos SetNextWindowSize SetNextWindowSizeConstraints "
           "SetNextWindowCollapsed SetNextWindowFocus SetNextWindowBgAlpha "
           "SetCursorPos SetCursorScreenPos SameLine Dummy Spacing Indent Unindent "
           "PushItemWidth SetNextItemWidth PushTextWrapPos PushID PopID BeginGroup "
           "EndGroup PushFont PopFont").split():
    WIDGET_CAT[_w] = "layout"
for _w in ("IsItemHovered IsItemActive IsItemFocused IsItemClicked IsItemEdited "
           "IsItemActivated IsItemDeactivated IsItemDeactivatedAfterEdit "
           "IsItemToggledOpen IsItemToggledSelection IsKeyDown IsKeyPressed "
           "IsKeyReleased IsMouseDown IsMouseClicked IsMouseDoubleClicked "
           "IsMouseReleased IsMouseHoveringRect IsWindowHovered IsWindowFocused "
           "IsWindowAppearing IsAnyItemHovered IsAnyItemActive IsCtrlDown IsAltDown "
           "IsShiftDown IsWindowDocked IsWindowCollapsed IsPopupOpen IsRectVisible "
           "IsItemVisible IsAnyItemFocused IsItemVisible IsMousePosValid").split():
    WIDGET_CAT[_w] = "event_query"

# ------------------------------------------------------------------ #
#  DERLENMIS DESEN TABLOSU (deterministik — tek gecis)
# ------------------------------------------------------------------ #
R_IMGUI_CALL = re.compile(r'\b(?:ImGui|imgui)\s*::\s*([A-Z]\w+)\s*\(')
R_HANDLER_IF = re.compile(
    r'(if\s*\(\s*(?:!)?\s*(?:ImGui|imgui)\s*::\s*(Button|SmallButton|InvisibleButton|'
    r'ImageButton|ArrowButton|Selectable|MenuItem|Checkbox|RadioButton|CheckboxFlags|'
    r'Combo|BeginTabItem|BeginPopupContextItem|BeginMenu|CollapsingHeader|TreeNode)'
    r'\s*\()')
R_EASING_DEF = re.compile(
    r'(?m)^[ \t]*(?:static\s+|inline\s+|constexpr\s+|template\s*<[^>]*>\s*)*'
    r'(?:float|double|auto|int|ImVec2|ImVec4|Vector2|vec2|[A-Za-z_][\w:]*)\s+'
    r'(\w*(?:ease|Ease|EASE|lerp|Lerp|Interp|interp|smooth|Smooth|tween|Tween|bezier|Bezier|anim|Anim)\w*)'
    r'\s*\([^)]*\)\s*(?:const\s*)?(?:noexcept\s*)?\{')
R_LERP_CALL = re.compile(r'\b(?:ImLerp|lerp|Lerp|lerpf|mix|finterp|LerpF|lerp_color|LerpColor)\s*\(')
R_TIME_DRV = re.compile(r'\b(?:GetTime\s*\(\s*\)|DeltaTime|IO\.Framerate|Framerate\s*\*|'
                        r'\bsin\s*\(\s*[^)]*GetTime|elapsed|smoothed_dt|anim_speed|animation_speed)\b')
R_PULSE = re.compile(r'\bsin\s*\(\s*(?:[^)]*?)\b(?:GetTime|time|elapsed|t)\b')
R_ALPHA_ANIM = re.compile(r'(?:alpha|Alpha| ALPHA)\s*\*|\*\s*anim|anim\s*\*|fade|Fade')
R_THEME_PRESET = re.compile(r'\b(StyleColorsDark|StyleColorsLight|StyleColorsClassic|StyleColorsAuto)\s*\(')
R_COLORS_SET = re.compile(
    r'Colors\[\s*ImGuiCol_(\w+)\s*\]\s*=\s*'
    r'(?:ImVec4|ImColor|vec4)?\s*\(?\s*([0-9.]+)[fF]?\s*,\s*([0-9.]+)[fF]?\s*,\s*([0-9.]+)[fF]?', re.I)
R_PUSHCOL = re.compile(
    r'PushStyleColor\s*\(\s*ImGuiCol_(\w+)\s*,\s*(?:ImVec4|ImColor)?\s*\(\s*'
    r'([0-9.]*)\s*[fF]?\s*,\s*([0-9.]*)\s*[fF]?\s*,\s*([0-9.]*)\s*[fF]?\s*(?:,\s*([0-9.]*)\s*[fF]?)?\s*\)')
R_COLORMACRO = re.compile(r'Colors\[\s*ImGuiCol_(\w+)\s*\]\s*=\s*\{?\s*(?:IM_COL32|ImVec4|ImColor)?\s*\(?\s*([0-9.]+)[fF]?\s*,\s*([0-9.]+)[fF]?\s*,\s*([0-9.]+)')
R_STYLEVAR = re.compile(r'SetColor?Var|StyleVar_|FrameRounding|WindowRounding|PopupRounding|GrabRounding|ScrollbarRounding|TabRounding|ChildRounding|WindowTitleAlign|FramePadding|WindowPadding|WindowBorderSize|FrameBorderSize|ItemSpacing|ButtonTextAlign|Alpha')
R_FONT = re.compile(r'(AddFontFromFileTTF|AddFontFromMemoryTTF|Fonts->AddFont|MergeMode|GlyphRanges|FontAwesome|Icons\.h|imgui_icon)')
R_BACKEND = re.compile(
    r'\b(imgui_impl_dx9|imgui_impl_dx10|imgui_impl_dx11|imgui_impl_dx12|imgui_impl_opengl2|'
    r'imgui_impl_opengl3|imgui_impl_vulkan|imgui_impl_sdl2?|imgui_impl_sdl3|imgui_impl_glfw|'
    r'imgui_impl_win32|imgui_impl_wgpu|imgui_impl_osx|imgui_impl_allegro5)\b')
R_HOOK = re.compile(r'\b(kiero|present\s*Hook|hkPresent|Hooked_Present|WndProc\s*\(|wndProc|'
                    r'swapChain|SwapChain|IDXGISwapChain|d3d9|d3d11|d3d12|ID3D11Device|'
                    r'IDirect3DDevice9|WS_EX_LAYERED|WS_EX_TRANSPARENT|CreateHook|MH_CreateHook|'
                    r'VMT|vtable hook|detour|Detour)\b')
R_LICENSE = re.compile(r'\b(keyauth|KeyAuth|KEYAUTH|hwid|HWID|GetHwid|serial\s*key|license\s*key|'
                       r'Lisans|lisans|authenticate|webhook.*auth|loader.*auth|GetMachineGuid)\b')
R_CUSTOM_CLASS = re.compile(
    r'(?m)^[ \t]*(?:class|struct)\s+(\w+)\s*(?::\s*[^{]+)?\s*\{')
R_RENDER_METH = re.compile(r'\b(?:void|bool|static\s+void|inline\s+void)\s+(?:render|Render|draw|Draw|show|Show|update|Update|begin|Begin)\s*\(')
R_KEYBIND = re.compile(r'\b(?:AddKeybind|Keybind|KeyBind|key_bind|BindKey|add_bind|add_hotkey|Hotkey)\w*\s*\(')
R_TAB_ANIM = re.compile(r'\b(?:anim|Anim|fade|Fade|slide|Slide|progress|offset)\w*\s*[*+-]?=\s*(?:lerp|lerpf|ImLerp|std::lerp)')
R_SUB = re.compile(r'^```|^\s*//|^\s*\*|^/\*')
R_NOTASCII = re.compile(r'[^\x09\x0a\x0d\x20-\x7e]')
R_LUA_MENU = re.compile(r'(?:imgui\.on_|imgui\.begin|imgui\.button|render\.|menu\.|ui\.|libs\.imgui|require\s*[\'"].*imgui)', re.I)

SRC_EXT = {".cpp", ".cc", ".cxx", ".c", ".h", ".hpp", ".hh", ".hxx", ".inl", ".lua"}
VENDOR_SKIP = re.compile(
    r'(^|/)(imgui|imgui-docking|imgui-master|imgui_bundle|deps|vendor|vcpkg|third[_-]?party|'
    r'external|packages|3rdparty|submodules?|libs?|external_libs|_deps|build)(/|$)', re.I)
# standart imgui kutuphane dosyalari — her repoda ayni, bilgi tasimaz
IMGUI_LIB_FILES = {
    "imgui.cpp", "imgui.h", "imgui_draw.cpp", "imgui_widgets.cpp", "imgui_demo.cpp",
    "imgui_tables.cpp", "imgui_internal.h", "imconfig.h", "imstb_rectpack.h",
    "imstb_textedit.h", "imstb_truetype.h", "imgui_impl_dx9.cpp", "imgui_impl_dx9.h",
    "imgui_impl_dx10.cpp", "imgui_impl_dx10.h", "imgui_impl_dx11.cpp", "imgui_impl_dx11.h",
    "imgui_impl_dx12.cpp", "imgui_impl_dx12.h", "imgui_impl_opengl2.cpp",
    "imgui_impl_opengl2.h", "imgui_impl_opengl3.cpp", "imgui_impl_opengl3.h",
    "imgui_impl_vulkan.cpp", "imgui_impl_vulkan.h", "imgui_impl_sdl.cpp",
    "imgui_impl_sdl.h", "imgui_impl_sdl2.cpp", "imgui_impl_sdl2.h", "imgui_impl_sdl3.cpp",
    "imgui_impl_sdl3.h", "imgui_impl_glfw.cpp", "imgui_impl_glfw.h",
    "imgui_impl_win32.cpp", "imgui_impl_win32.h", "imgui_impl_wgpu.cpp",
    "imgui_impl_wgpu.h", "imgui_impl_osx.mm", "imnodes.cpp", "imnodes.h",
    "imgui_stdlib.cpp", "imgui_stdlib.h",
}
NAME_PRI = re.compile(
    r'(menu|ui|gui|cheat|hack|hack_menu|aimbot|esp|overlay|window|form|page|tab|render|'
    r'draw|theme|style|anim|widget|panel|main|dll|hook|inject|keyauth|loader|license|'
    r'hwid|auth|window|tabs|features|config|settings)', re.I)
BAD_EXT = re.compile(r'\.(exe|dll|lib|a|so|dylib|bin|zip|png|jpg|jpeg|gif|bmp|ico|ttf|otf|'
                     r'wav|mp3|pdf|md|txt|json|xml|yml|yaml|bat|ps1|sh|py|cs|res|rc|manifest|'
                     r'sln|vcxproj|filters|props|o|obj|pdb|gch|pch|ilk)$', re.I)


# ------------------------------------------------------------------ #
#  KOD YAKALAMA — GERCEK KAYNAK KOD parcasi cikarici
# ------------------------------------------------------------------ #
def _balenced_block(text, open_pos, cap=LINE_CAP):
    """open_pos: '{' konumu. Eslesen '}''e kadar goturur (string/comment kabasi)."""
    depth = 0
    i = open_pos
    n = len(text)
    line = 1
    while i < n and line <= cap:
        ch = text[i]
        if ch == '\n':
            line += 1
        elif ch == '{':
            depth += 1
        elif ch == '}':
            depth -= 1
            if depth == 0:
                return text[open_pos:i + 1]
        elif ch == '"':                      # string atla
            i += 1
            while i < n and text[i] != '"':
                if text[i] == '\\':
                    i += 1
                if text[i] == '\n':
                    break
                i += 1
        elif ch == "'":
            j = text.find("'", i + 1)
            i = j if j > 0 else i
        elif ch == '/' and i + 1 < n and text[i + 1] == '/':
            j = text.find('\n', i)
            if j < 0:
                break
            line += 1
            i = j
        elif ch == '/' and i + 1 < n and text[i + 1] == '*':
            j = text.find('*/', i)
            if j < 0:
                break
            line += text.count('\n', i, j)
            i = j
        i += 1
    return text[open_pos:i + 1] if i < n else text[open_pos:]


def _line_start(text, pos):
    return text.rfind('\n', 0, pos) + 1


def capture_stmt(text, pos, cap=LINE_CAP):
    """pos: desenin konumu. Ifade satirini + varsa acilan blogu YAKALAR (gercek kod)."""
    ls = _line_start(text, pos)
    nxt_brace = text.find('{', pos)
    nl = text.find('\n', pos)
    # if (X(...)) { ... } veya for(...){...} — blok yakala
    if 0 < nxt_brace and (nl < 0 or nxt_brace < nl + 3):
        # satir basina don, kac satir yukari sigoruz (if satiri)
        head = text[ls:text.find(')', pos)]
        start = ls if len(head) < 400 else pos
        return (text[start:nxt_brace].strip('\n ') + ' '
                + _balenced_block(text, nxt_brace, cap)).strip()[:4000]
    le = text.find('\n', pos)
    if le < 0:
        le = len(text)
    return text[ls:le].strip()[:600]


def capture_func(text, pos, cap=LINE_CAP + 16):
    """pos: fonksiyon imzasi konumu. Imza + tam govde (tema/easing fonksiyonlari)."""
    ls = _line_start(text, pos)
    brace = text.find('{', pos)
    nl = text.find('\n', pos)
    if 0 < brace and brace < nl + 4:          # govde hemen sonra
        sig = text[ls:brace].strip('\n ')
        return (sig + ' ' + _balenced_block(text, brace, cap)).strip()[:7000]
    if nl < 0:
        nl = len(text)
    return text[ls:nl].strip()[:600]          # imza tek (inline/init-list)


def _is_anim_name(fn):
    """isim GERCEKTEN animasyon mu? — 'release'/'please' gibi 'ease'
    alt-dizisi tuzaklarini token bazli ayiklar."""
    toks = re.split(r'_|(?<=[a-z])(?=[A-Z])', fn)
    for t in toks:
        tl = t.lower()
        if tl.startswith(('ease', 'lerp', 'tween', 'anim', 'interp',
                          'smooth', 'bezier', 'spring', 'fade')):
            return True
    return False


def _body_is_math(code):
    """govde matematik animasyon kodu mi? (pow/sin/cos/sqrt/lerp/0..1 karisimi)"""
    if not code or code.count('\n') < 1:
        return False
    if re.search(r'pow\s*\(|sin\s*\(|cos\s*\(|sqrt\s*\(|\bImLerp\s*\(|\bstd::lerp', code):
        return True
    if re.search(r'\b1\.0f?\s*[-+*/]|[-+*/]\s*\b0?\.?[0-9]+f?\s*[-+;)\s]', code) and \
       re.search(r'\breturn\b|\bf\s*=', code):
        return True
    return False


def _clean(s):
    return R_NOTASCII.sub('?', s)


# ------------------------------------------------------------------ #
#  TEK DOSYA ANALIZI — deterministik desen gecisi
# ------------------------------------------------------------------ #
def analyze_text(text, path, is_lua=False):
    """bir dosyanin tum info'su — GERCEK KOD parcalariyla."""
    info = {"file": path}
    n = len(text)

    # --- widget envanteri + unknown_objectxN --------------------------------
    widgets, unknown = {}, {}
    for m in R_IMGUI_CALL.finditer(text):
        name = m.group(1)
        code = capture_stmt(text, m.start(), 24)
        d = widgets if name in KNOWN else unknown
        e = d.get(name)
        if e is None:
            d[name] = {"count": 1, "code": code, "file": path}
        else:
            e["count"] += 1
    if widgets:
        info["widgets"] = widgets
    if unknown:
        info["unknown_objects"] = unknown      # algoritma disi hicbir sey kalmasin

    # --- obje eventleri: if(ImGui::X(...)) { ... } handler bloklari ----------
    handlers = []
    for m in R_HANDLER_IF.finditer(text):
        w = m.group(1)
        handlers.append({"event": "on_" + w, "widget": w,
                         "code": _clean(capture_stmt(text, m.start(), 40)),
                         "file": path})
        if len(handlers) >= 25:
            break
    if handlers:
        info["event_handlers"] = handlers

    # --- animasyon: easing TANIMLARI (tam fonksiyon govdesi) ------------------
    easing = []
    for m in R_EASING_DEF.finditer(text):
        fn = m.group(1)
        if len(fn) > 3 and _is_anim_name(fn):
            code = _clean(capture_func(text, m.start(), 40))
            if _body_is_math(code):
                easing.append({"name": fn, "file": path, "code": code})
        if len(easing) >= 12:
            break
    if easing:
        info["anim_easing"] = easing

    # --- animasyon suruculeri: lerp * zaman ----------------------------------
    lerp_n = len(R_LERP_CALL.findall(text))
    tdrv_n = len(R_TIME_DRV.findall(text))
    pulse_n = len(R_PULSE.findall(text))
    ta_n = len(R_TAB_ANIM.findall(text))
    anim_bits = []
    if lerp_n and tdrv_n:                      # ikisi birden = canli animasyon
        for m in R_LERP_CALL.finditer(text):
            anim_bits.append(_clean(capture_stmt(text, m.start(), 14)))
            if len(anim_bits) >= 10:
                break
        info["anim_drivers"] = {"lerp": lerp_n, "time": tdrv_n,
                                "pulse": pulse_n, "val_anim": ta_n,
                                "code": anim_bits}
    elif tdrv_n and (pulse_n or ta_n or R_ALPHA_ANIM.search(text)):
        for m in (R_PULSE.finditer(text) if pulse_n else R_TAB_ANIM.finditer(text)):
            anim_bits.append(_clean(capture_stmt(text, m.start(), 14)))
            if len(anim_bits) >= 10:
                break
        info["anim_drivers"] = {"lerp": lerp_n, "time": tdrv_n,
                                "pulse": pulse_n, "val_anim": ta_n,
                                "code": anim_bits}

    # --- animasyonlu objeler: anim durumu tasiyan widget blogu ---------------
    anim_obj = []
    for m in R_TAB_ANIM.finditer(text):
        ctx = text[max(0, m.start() - 400):m.start() + 700]
        if re.search(r'ImGui|Button|window|Window|menu|Menu|tab|Tab|color|Color|rect|Rect', ctx):
            anim_obj.append({"file": path, "code": _clean(ctx.strip()[:1400])})
        if len(anim_obj) >= 6:
            break
    if anim_obj:
        info["animated_objects"] = anim_obj

    # --- tema: Colors[...] / PushStyleColor ile GERCEK RGBA ------------------
    palette = []
    for rx in (R_COLORS_SET, R_COLORMACRO):
        for m in rx.finditer(text):
            rgb = [m.group(i) for i in (2, 3, 4)]
            palette.append({"slot": m.group(1), "rgb": rgb, "file": path,
                            "code": _clean(text[_line_start(text, m.start()):
                                                text.find('\n', m.start())][:300])})
            if len(palette) >= 40:
                break
        if len(palette) >= 40:
            break
    push = []
    for m in R_PUSHCOL.finditer(text):
        push.append({"slot": m.group(1),
                     "rgba": [m.group(i) for i in (2, 3, 4, 5) if m.group(i)],
                     "file": path})
        if len(push) >= 30:
            break
    theme_hits = len(R_STYLEVAR.findall(text))
    presets = list(set(R_THEME_PRESET.findall(text)))
    if palette or push or theme_hits or presets:
        info["theme"] = {"palette": palette, "push_style": push,
                        "style_var_hits": theme_hits, "presets": presets}
        # tam tema FONKSIYONU (>=6 Colors atamasi iceren) — tam govde
        for fm in re.finditer(r'(?m)^[ \t]*(?:static\s+)?(?:void|inline\s+void)\s+(\w+)\s*\([^)]*\)\s*\{',
                              text):
            seg_end = min(fm.end() + 6000, n)
            seg = text[fm.end():seg_end]
            if seg.count('Colors[') >= 6 or seg.count('PushStyleColor') >= 8:
                info["theme"].setdefault("functions", []).append(
                    {"name": fm.group(1), "file": path,
                     "code": _clean(capture_func(text, fm.start(), 80))})
                if len(info["theme"]["functions"]) >= 4:
                    break

    # --- fontlar ---------------------------------------------------------------
    fonts = R_FONT.findall(text)
    if fonts:
        fex = R_FONT.search(text)
        info["fonts"] = {"hits": len(fonts),
                         "code": _clean(capture_stmt(text, fex.start(), 10))}

    # --- backend / hook / lisans ----------------------------------------------
    be = list(set(R_BACKEND.findall(text)))
    if be:
        info["backends"] = be
    hk = []
    for m in R_HOOK.finditer(text):
        hk.append(m.group(1))
        if len(hk) >= 12:
            break
    if hk:
        info["hook"] = hk
    lic = []
    for m in R_LICENSE.finditer(text):
        lic.append(m.group(1))
        if len(lic) >= 8:
            break
    if lic:
        info["license"] = lic

    # --- ozel obje: custom widget siniflari (wrapper frameworkler) -----------
    customs = []
    for m in R_CUSTOM_CLASS.finditer(text):
        cname = m.group(1)
        if cname.lower() in ("imvec2", "imvec4", "imcolor", "imgui", "imdrawlist"):
            continue
        cls = capture_func(text, m.start(), 70)
        if ("ImGui::" in cls or "imgui." in cls) and \
           re.search(r'\b(render|draw|show|begin|end|update)\w*\s*\(', cls, re.I):
            methods = list(set(R_RENDER_METH.findall(cls)))[:6]
            customs.append({"class": cname, "methods": methods,
                            "file": path, "code": _clean(cls)})
        if len(customs) >= 8:
            break
    if customs:
        info["custom_objects"] = customs

    # --- form yapisi ---------------------------------------------------------
    w = widgets or {}
    info["form"] = {
        "windows": w.get("Begin", {}).get("count", 0),
        "child_windows": w.get("BeginChild", {}).get("count", 0),
        "tab_bars": w.get("BeginTabBar", {}).get("count", 0),
        "tab_items": w.get("BeginTabItem", {}).get("count", 0),
        "popups": (w.get("BeginPopup", {}).get("count", 0)
                   + w.get("BeginPopupModal", {}).get("count", 0)),
        "menus": (w.get("BeginMenuBar", {}).get("count", 0)
                  + w.get("BeginMainMenuBar", {}).get("count", 0)),
        "tables": w.get("BeginTable", {}).get("count", 0),
        "listboxes": w.get("BeginListBox", {}).get("count", 0),
    }
    if is_lua:
        for k in list(info):
            if k in ("widgets", "unknown_objects", "event_handlers"):
                info[k] = info[k]
        info["lua"] = True
    return info


# ------------------------------------------------------------------ #
#  DOSYA SECIMI — repo icinde imgui'ye deger katan dosyalar
# ------------------------------------------------------------------ #
def score_member(name, size):
    low = name.lower()
    base = low.rsplit('/', 1)[-1]
    if base in IMGUI_LIB_FILES:
        return -1                      # kutuphanenin kendisi: bilgi tasimaz
    if not low.endswith(SRC_EXT):
        return -1
    if size > MAX_FILE:
        return -1
    if BAD_EXT.search(low):
        return -1
    if VENDOR_SKIP.search(low) and not NAME_PRI.search(base):
        return -1
    score = 1
    if NAME_PRI.search(base):
        score += 6
    if NAME_PRI.search(low):
        score += 2
    if base.endswith(('.cpp', '.cc', '.cxx')):
        score += 2                     # govde kodu en degerli
    if base.endswith(('.h', '.hpp')):
        score += 1
    if base.endswith('.lua'):
        score += 1
    if size > 120 * 1024:
        score -= 1
    if 'test' in base or 'example' in base or 'demo' in base:
        score -= 3
    return score


SRC_EXT = tuple(SRC_EXT)   # tekrar tanimla (yukaridaki satir duzeltmesi)


def pick_files(tar):
    """tarball uyeleri icinden en degerli MAX_FILES dosya."""
    scored = []
    has_lib = set()
    for m in tar:
        if not m.isfile():
            continue
        name = m.name
        base = name.lower().rsplit('/', 1)[-1]
        if base in IMGUI_LIB_FILES:
            has_lib.add(base.rsplit('.', 1)[0].replace('imgui_impl_', ''))
            continue
        if name.endswith('.lua') or name.endswith(SRC_EXT):
            s = score_member(name, m.size)
            if s > 0:
                scored.append((s, m.size, name))
    scored.sort(key=lambda x: (-x[0], x[1]))
    return [x[2] for x in scored[:MAX_FILES]], has_lib


# ------------------------------------------------------------------ #
#  REPO ISLEME — indir, analiz et, info uret
# ------------------------------------------------------------------ #
S = requests.Session()
S.headers.update(UA)
_tl = threading.local()


def _sess():
    if getattr(_tl, "s", None) is None:
        _tl.s = requests.Session()
        _tl.s.headers.update(UA)
    return _tl.s


def fetch_repo(full, timeout=28):
    """repo tarball'ini indir (codeload — API limiti haric) -> info dict"""
    url = f"https://codeload.github.com/{full}/tar.gz/HEAD"
    try:
        r = _sess().get(url, timeout=timeout, stream=True)
    except requests.RequestException:
        return {"repo": full, "status": "net_error"}
    if r.status_code == 404:
        return {"repo": full, "status": "gone"}
    if r.status_code in (403, 429):
        return {"repo": full, "status": "rate"}
    if r.status_code != 200:
        return {"repo": full, "status": f"http_{r.status_code}"}
    clen = int(r.headers.get("content-length") or 0)
    if clen > MAX_TARBALL:
        return {"repo": full, "status": "too_big", "size": clen}
    buf = io.BytesIO()
    total = 0
    try:
        for chunk in r.iter_content(chunk_size=1 << 18):
            buf.write(chunk)
            total += len(chunk)
            if total > MAX_TARBALL:
                return {"repo": full, "status": "too_big", "size": total}
    except (requests.RequestException, IOError):
        # v1.1: akis sirasinda kopma — is parcacigini OLDURME, atla
        return {"repo": full, "status": "net_error"}
    buf.seek(0)
    try:
        tar = tarfile.open(fileobj=buf, mode="r:gz")
    except tarfile.TarError:
        return {"repo": full, "status": "tar_error"}

    files, has_lib = pick_files(tar)
    base = {"repo": full, "status": "ok", "analyzed_files": [],
            "backends_seen": sorted(has_lib)[:10]}
    if not files:
        base["status"] = "no_src"
        return base
    for fname in files:
        try:
            m = tar.getmember(fname)
        except KeyError:
            continue
        f = tar.extractfile(m)
        if not f:
            continue
        raw = f.read()
        if len(raw) > MAX_FILE:
            continue
        try:
            text = raw.decode('utf-8', errors='replace')
        except Exception:
            continue
        if not text.strip():
            continue
        try:
            finfo = analyze_text(text, fname, is_lua=fname.endswith('.lua'))
        except Exception:
            continue
        if finfo.get("widgets") or finfo.get("anim_easing") or \
           finfo.get("anim_drivers") or finfo.get("theme") or \
           finfo.get("custom_objects") or finfo.get("event_handlers"):
            base["analyzed_files"].append(finfo)
    if not base["analyzed_files"]:
        base["status"] = "no_imgui"
    return base


def compact(info):
    """shard'a yazilacak kompakt info — tum bilgi KOD DAHIL saklanir."""
    out = {k: info[k] for k in ("repo", "status") if k in info}
    if info.get("analyzed_files"):
        out["n_files"] = len(info["analyzed_files"])
        out["backends"] = info.get("backends_seen", [])
        # dosyalari birlestir: ust duzey toplanim
        agg = {"widgets": {}, "unknown_objects": {}, "event_handlers": [],
               "anim_easing": [], "anim_drivers": [], "animated_objects": [],
               "theme": None, "fonts": [], "backends": [], "hook": [],
               "license": [], "custom_objects": []}
        form = {"windows": 0, "child_windows": 0, "tab_bars": 0, "tab_items": 0,
                "popups": 0, "menus": 0, "tables": 0, "listboxes": 0}
        for finfo in info["analyzed_files"]:
            for k in ("widgets", "unknown_objects"):
                for w, d in (finfo.get(k) or {}).items():
                    e = agg[k].get(w)
                    if e is None:
                        agg[k][w] = {"count": d["count"], "code": d["code"],
                                     "file": d["file"]}
                    else:
                        e["count"] += d["count"]
            for k in ("event_handlers", "anim_easing", "animated_objects",
                      "custom_objects"):
                agg[k] += finfo.get(k) or []
            d = finfo.get("anim_drivers")
            if d:
                prev = agg["anim_drivers"][0] if agg["anim_drivers"] else None
                if prev:
                    for kk in ("lerp", "time", "pulse", "val_anim"):
                        prev[kk] = prev.get(kk, 0) + d.get(kk, 0)
                    prev["code"] = (prev.get("code") or []) + (d.get("code") or [])
                else:
                    agg["anim_drivers"].append(dict(d))
            th = finfo.get("theme")
            if th:
                if agg["theme"] is None:
                    agg["theme"] = {"palette": [], "push_style": [],
                                    "style_var_hits": 0, "functions": [],
                                    "presets": []}
                agg["theme"]["palette"] += th.get("palette", [])[:20]
                agg["theme"]["push_style"] += th.get("push_style", [])[:20]
                agg["theme"]["style_var_hits"] += th.get("style_var_hits", 0)
                agg["theme"]["functions"] += th.get("functions", [])[:2]
                agg["theme"]["presets"] = list(dict.fromkeys(
                    agg["theme"]["presets"] + th.get("presets", [])))
            for k in ("fonts", "backends", "hook", "license"):
                v = finfo.get(k)
                if not v:
                    continue
                if k == "fonts":
                    agg["fonts"].append(v)
                elif isinstance(v, list):
                    agg[k] = list(dict.fromkeys(agg[k] + v))
            for fkey in form:
                form[fkey] += (finfo.get("form") or {}).get(fkey, 0)
        # kirpma sinirlari — shard boyutu kontrolu
        agg["event_handlers"] = agg["event_handlers"][:12]
        agg["anim_easing"] = agg["anim_easing"][:8]
        agg["animated_objects"] = agg["animated_objects"][:4]
        agg["custom_objects"] = agg["custom_objects"][:6]
        if agg["theme"]:
            agg["theme"]["palette"] = agg["theme"]["palette"][:24]
            agg["theme"]["push_style"] = agg["theme"]["push_style"][:16]
            agg["theme"]["functions"] = agg["theme"]["functions"][:2]
        for drv in agg["anim_drivers"]:
            drv["code"] = (drv.get("code") or [])[:8]
        out["info"] = agg
        out["form"] = form
        ft = []
        w = form
        if w["tab_items"] >= 2:
            ft.append("tabbed")
        if w["menus"]:
            ft.append("menubar")
        if w["child_windows"] >= 3:
            ft.append("child_tree")
        if w["popups"]:
            ft.append("popup")
        if w["windows"] >= 2:
            ft.append("multi_window")
        if w["listboxes"]:
            ft.append("listbox")
        if w["tables"]:
            ft.append("table")
        out["form_types"] = ft
    return out


# ------------------------------------------------------------------ #
#  DURGI + SHARD YAZICI
# ------------------------------------------------------------------ #
def load_state():
    if os.path.exists(STATE_F):
        return json.load(open(STATE_F))
    return {"done": {}, "cursor": 0, "shard": 0, "shard_n": 0, "ok": 0,
            "with_imgui": 0}


class ShardWriter:
    """infos/shard_XXXXX.jsonl.gz — 2000 repo/shard, append guvenli."""

    def __init__(self, state):
        os.makedirs(INFOS_DIR, exist_ok=True)
        self.state = state
        self.path = f"{INFOS_DIR}/shard_{state['shard']:05d}.jsonl.gz"
        self.n = state["shard_n"]
        self.lock = threading.Lock()

    def write(self, line):
        with self.lock:
            with gzip.open(self.path, "at") as f:
                f.write(json.dumps(line, ensure_ascii=False) + "\n")
            self.n += 1
            self.state["shard_n"] = self.n
            if self.n >= SHARD_REPOS:
                self.state["shard"] += 1
                self.state["shard_n"] = 0
                self.path = f"{INFOS_DIR}/shard_{self.state['shard']:05d}.jsonl.gz"
                self.n = 0


PRI_WORDS = ("imgui", "im-menu", "immenu", "menu", "cheat", "aimbot",
             "esp", "overlay", "keyauth", "loader", "hack", "hile",
             "trainer", "mod menu", "mod-menu", "injector")


def priority_key(fn, rec):
    """imgui-etiketli > cheat-sahasi C/C++ > diger C/C++ > geri kalan evren."""
    t = (fn + ' ' + (rec.get('desc') or '') + ' '
         + ' '.join(rec.get('topics') or [])).lower()
    lang = rec.get('lang')
    cpp = lang in ('C++', 'C', 'C#')
    if 'imgui' in t:
        rank = 0
    elif any(w in t for w in PRI_WORDS[1:6]) and cpp:
        rank = 1
    elif cpp:
        rank = 2
    elif any(w in t for w in PRI_WORDS[1:6]):
        rank = 3
    else:
        rank = 4
    return (rank, -(rec.get('stars') or 0))


def main():
    budget = float(sys.argv[1]) if len(sys.argv) > 1 else 545
    workers = int(sys.argv[2]) if len(sys.argv) > 2 else 10
    mode = sys.argv[3] if len(sys.argv) > 3 else "main"
    deadline = time.time() + budget
    corpus = json.load(open(CORPUS_F))["repos"]
    st = load_state()
    done = st["done"]
    writer = ShardWriter(st)

    # oncelik sirasi: cheat sahasi + yildiz
    # v1.2 modlar: main=non-fork | forks=sadece fork evreni
    if mode == "forks":
        todo = [fn for fn, r in corpus.items()
                if fn not in done and r.get("fork")]
    else:
        todo = [fn for fn, r in corpus.items()
                if fn not in done and not r.get("fork")]
    todo.sort(key=lambda fn: priority_key(fn, corpus[fn]))
    print(f"DEVINFO[{mode}]: korpus={len(corpus)} | islenecek={len(todo)} | "
          f"biten={len(done)} (imgui'li {st['with_imgui']}) | "
          f"sure={budget:.0f}s | isci={workers}", flush=True)

    stat = {"ok": 0, "err": 0, "imgui": 0}
    lock = threading.Lock()
    idx = [0]
    fails = st.setdefault("fails", {})

    def work(fn):
        if time.time() > deadline:
            return
        try:
            info = fetch_repo(fn)
        except Exception:
            # v1.1: hangi hata olursa olsun is parcacigi asla olmesin
            info = {"repo": fn, "status": "panic"}
        with lock:
            if idx[0] % 500 == 0:
                print(f"  [{idx[0]}] {fn} -> {info['status']}", flush=True)
            idx[0] += 1
            done[fn] = info["status"]
            if info["status"] == "ok":
                stat["ok"] += 1
                fails.pop(fn, None)
                if info.get("analyzed_files"):
                    stat["imgui"] += 1
                    writer.write(compact(info))
                st["ok"] = st.get("ok", 0) + 1
                if info.get("analyzed_files"):
                    st["with_imgui"] = st.get("with_imgui", 0) + 1
            elif info["status"] in ("rate", "net_error", "panic"):
                stat["err"] += 1
                done.pop(fn)          # gecici hata: sonraki turda tekrar dene
                fails[fn] = fails.get(fn, 0) + 1
                if fails[fn] >= 3:    # 3 kez dustu -> zehirli, kalici atla
                    done[fn] = info["status"] + "_dead"
                    fails.pop(fn, None)
            else:
                stat["err"] += 1

    with ThreadPoolExecutor(max_workers=workers) as ex:
        CH = max(workers * 4, 24)
        for i0 in range(0, len(todo), CH):
            if time.time() > deadline:
                break
            list(ex.map(work, todo[i0:i0 + CH]))

    json.dump(st, open(STATE_F, "w"), ensure_ascii=False)
    print(f"DEVINFO DURUM: bu tur {stat['ok']} ok / {stat['err']} atlandi | "
          f"imgui'li {stat['imgui']} | toplam bitti {len(done)} | "
          f"shard={st['shard']}#{st['shard_n']}", flush=True)


if __name__ == "__main__":
    main()
