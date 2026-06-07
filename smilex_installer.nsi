!define APP_NAME "SmileX AI"
!define APP_VERSION "1.0"
!define APP_EXE "SmileX.exe"

Name "${APP_NAME}"
OutFile "SmileX_Setup.exe"
InstallDir "$PROGRAMFILES\SmileX"
RequestExecutionLevel admin
SetCompressor lzma

!include "MUI2.nsh"
!define MUI_ICON "smilex_icon.ico"
!define MUI_UNICON "smilex_icon.ico"
!define MUI_WELCOMEPAGE_TITLE "Welcome to SmileX AI"
!define MUI_WELCOMEPAGE_TEXT "Your personal AI assistant — like Iron Man JARVIS.$\n$\nClick Next to install SmileX AI."
!define MUI_FINISHPAGE_RUN "$INSTDIR\${APP_EXE}"
!define MUI_FINISHPAGE_RUN_TEXT "Launch SmileX AI now!"
!define MUI_FINISHPAGE_TITLE "SmileX AI Installed!"
!define MUI_FINISHPAGE_TEXT "SmileX is ready!$\n$\nFirst launch will ask for your FREE Groq API key.$\nGet it at: console.groq.com$\n$\nClick Finish to start!"

!insertmacro MUI_PAGE_WELCOME
!insertmacro MUI_PAGE_DIRECTORY
!insertmacro MUI_PAGE_INSTFILES
!insertmacro MUI_PAGE_FINISH
!insertmacro MUI_UNPAGE_CONFIRM
!insertmacro MUI_UNPAGE_INSTFILES
!insertmacro MUI_LANGUAGE "English"

Section "Install"
    SetOutPath "$INSTDIR"
    File "dist\SmileX.exe"
    File "smilex_ui.html"
    File "smilex_setup.html"
    File "smilex_icon.ico"

    WriteRegStr HKCU "Software\SmileX" "" "$INSTDIR"
    WriteUninstaller "$INSTDIR\Uninstall.exe"

    WriteRegStr HKLM "Software\Microsoft\Windows\CurrentVersion\Uninstall\SmileX" "DisplayName" "${APP_NAME}"
    WriteRegStr HKLM "Software\Microsoft\Windows\CurrentVersion\Uninstall\SmileX" "UninstallString" "$INSTDIR\Uninstall.exe"
    WriteRegStr HKLM "Software\Microsoft\Windows\CurrentVersion\Uninstall\SmileX" "DisplayVersion" "${APP_VERSION}"
    WriteRegStr HKLM "Software\Microsoft\Windows\CurrentVersion\Uninstall\SmileX" "InstallLocation" "$INSTDIR"

    CreateShortCut "$DESKTOP\SmileX AI.lnk" "$INSTDIR\${APP_EXE}" "" "$INSTDIR\smilex_icon.ico"
    CreateDirectory "$SMPROGRAMS\SmileX AI"
    CreateShortCut "$SMPROGRAMS\SmileX AI\SmileX AI.lnk" "$INSTDIR\${APP_EXE}"
    CreateShortCut "$SMPROGRAMS\SmileX AI\Uninstall.lnk" "$INSTDIR\Uninstall.exe"
SectionEnd

Section "Uninstall"
    Delete "$INSTDIR\SmileX.exe"
    Delete "$INSTDIR\smilex_ui.html"
    Delete "$INSTDIR\smilex_setup.html"
    Delete "$INSTDIR\smilex_icon.ico"
    Delete "$INSTDIR\smilex_config.json"
    Delete "$INSTDIR\Uninstall.exe"
    RMDir "$INSTDIR"
    Delete "$DESKTOP\SmileX AI.lnk"
    Delete "$SMPROGRAMS\SmileX AI\SmileX AI.lnk"
    Delete "$SMPROGRAMS\SmileX AI\Uninstall.lnk"
    RMDir "$SMPROGRAMS\SmileX AI"
    DeleteRegKey HKLM "Software\Microsoft\Windows\CurrentVersion\Uninstall\SmileX"
    DeleteRegKey HKCU "Software\SmileX"
SectionEnd
