@echo off
rem Fabrique l'installateur de Pixane Photo : publication\installateur\Pixane-Photo-Setup-<version>-64bits.exe
rem Il faut Inno Setup 7 (gratuit) : https://jrsoftware.org/isdl.php
rem La version se change dans pixane\__init__.py (__version__) avant chaque nouvel installateur.
rem Resultat detaille dans installateur.log.
cd /d "%~dp0"
setlocal

set ISCC=
for %%p in ("%ProgramFiles%\Inno Setup 7\ISCC.exe" "%ProgramFiles(x86)%\Inno Setup 7\ISCC.exe" "%ProgramFiles%\Inno Setup 6\ISCC.exe" "%ProgramFiles(x86)%\Inno Setup 6\ISCC.exe" "%LocalAppData%\Programs\Inno Setup 7\ISCC.exe" "%LocalAppData%\Programs\Inno Setup 6\ISCC.exe") do (
  if exist %%p set ISCC=%%p
)
if not defined ISCC for /f "delims=" %%i in ('where ISCC.exe 2^>nul') do set ISCC="%%i"

call :work > installateur.log 2>&1

if defined NOM if exist "publication\installateur\%NOM%" explorer /select,"publication\installateur\%NOM%"
endlocal
goto :eof

:work
echo === Preparation des fichiers (Python, bibliotheques, Pixane) ===
".venv\Scripts\python.exe" installateur\preparer.py
if errorlevel 1 (
  echo ECHEC de la preparation.
  goto :done
)
set /p VERSION=<publication\version.txt
rem Marque essai (ESSAI = True dans pixane\__init__.py) : installateur fabrique avant la publication.
set MARQUE=
set /p MARQUE=<publication\marque.txt
set NOM=Pixane-Photo-Setup-%VERSION%-64bits.exe
set OPTION=
if "%MARQUE%"=="essai" set NOM=Pixane-Photo-Setup-%VERSION%-essai-64bits.exe
if "%MARQUE%"=="essai" set OPTION=/DMarque=essai
echo.
echo === Inno Setup, version %VERSION% ===
if not defined ISCC (
  echo Inno Setup est introuvable. Installe-le depuis https://jrsoftware.org/isdl.php puis relance ce fichier.
  goto :done
)
echo Compilateur : %ISCC%
%ISCC% /DAppVersion=%VERSION% %OPTION% installateur\Pixane.iss
if errorlevel 1 (
  echo ECHEC de l'installateur.
  goto :done
)
echo.
echo Installateur cree : publication\installateur\%NOM%
:done
echo.
echo === FIN ===
goto :eof
