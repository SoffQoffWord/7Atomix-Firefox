!include nsDialogs.nsh
Var FxWinLang
Var FxSelection
Var FxList
Var FxLang
Var FxPrev
Var FxFrench
Var FxError

Function FxDetect
  System::Call 'kernel32::GetUserDefaultUILanguage() i.r0'
  IntOp $FxFrench $0 & 1023
  System::Call 'kernel32::LCIDToLocaleName(i r0, w .r2, i 85, i 0) i.r3'
  StrCpy $FxWinLang $2
  StrCmp $3 0 fallback
  !include locales.nsh
fallback:
  StrCpy $FxWinLang "en-US"
ready:
FunctionEnd

Function FxChoose
  StrCpy $PageName "Language"
  Call FxDetect
  StrCmp $FxSelection "" 0 +2
  StrCpy $FxSelection 0
  GetDlgItem $0 $HWNDPARENT 1046
  ShowWindow $0 ${SW_SHOW}
  ${If} $FxFrench == 12
    !insertmacro MUI_HEADER_TEXT "Langue de Firefox" "Sélectionnez la langue du navigateur."
  ${Else}
    !insertmacro MUI_HEADER_TEXT "Firefox language" "Choose the language of your browser."
  ${EndIf}
  nsDialogs::Create 1018
  Pop $0
  StrCmp $0 error 0 +2
  Quit
  ${If} $FxFrench == 12
    StrCpy $1 "Langue du navigateur"
    StrCpy $2 "Langue de Windows ($FxWinLang)"
    StrCpy $3 "Les langues sont incluses. La suite de l’assistant est en anglais. Un profil existant peut conserver sa préférence de langue."
    StrCpy $4 "7Atomix  •  Windows 7  •  Compilation non officielle"
  ${Else}
    StrCpy $1 "Browser language"
    StrCpy $2 "Windows language ($FxWinLang)"
    StrCpy $3 "Languages are included. Setup continues in English. An existing profile may keep its language preference."
    StrCpy $4 "7Atomix  •  Windows 7  •  Unofficial build"
  ${EndIf}
  ${NSD_CreateLabel} 0 10u 100% 12u "$1"
  Pop $0
  ${NSD_CreateDropList} 0 27u 100% 102u ""
  Pop $FxList
  ${NSD_CB_AddString} $FxList "$2"
  !include fxitems.nsh
  SendMessage $FxList ${CB_SETCURSEL} $FxSelection 0
  ${NSD_CreateLabel} 0 54u 100% 46u "$3"
  Pop $0
  ${NSD_CreateLabel} 0 121u 100% 15u "$4"
  Pop $0
  ${NSD_SetFocus} $FxList
  nsDialogs::Show
FunctionEnd

Function FxResolve
  StrCpy $FxLang $FxWinLang
  !include fxcodes.nsh
FunctionEnd

Function FxStage
  StrCpy $FxError 1
  ClearErrors
  CreateDirectory "$EXEDIR\core\browser\defaults\preferences"
  IfErrors failed
  FileOpen $0 "$EXEDIR\core\browser\defaults\preferences\windows-locale.js" w
  IfErrors failed
  FileWrite $0 'pref("intl.locale.requested", "$FxLang");$\r$\n'
  FileClose $0
  IfErrors failed
  StrCpy $FxError 0
failed:
FunctionEnd

Function FxLeave
  SendMessage $FxList ${CB_GETCURSEL} 0 0 $FxSelection
  Call FxResolve
  Call FxStage
  ${If} $FxError != 0
    MessageBox MB_ICONSTOP "Language pack unavailable / Pack de langue indisponible ($FxLang)"
    Abort
  ${EndIf}
FunctionEnd
