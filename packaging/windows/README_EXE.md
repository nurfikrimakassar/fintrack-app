# Build FinTrack ke EXE (Windows)

Folder ini dibuat khusus packaging agar tidak menimpa folder utama `Fintrack App`.
Semua hasil build akan keluar ke folder baru (sibling): `FinTrack_EXE_Output`.

## Output

Lokasi output:
- `../FinTrack_EXE_Output/dist/FinTrack.exe`
- `../FinTrack_EXE_Output/build/`
- `../FinTrack_EXE_Output/spec/`

## Cara Build (disarankan)

### Opsi 1 - PowerShell

Jalankan di Windows:

```powershell
cd packaging\windows
powershell -ExecutionPolicy Bypass -File .\build_exe_windows.ps1
```

### Opsi 2 - CMD

Jalankan di Windows:

```bat
cd packaging\windows
build_exe_windows.bat
```

## Kenapa harus build di Windows?

`PyInstaller` membuat binary sesuai OS host:
- Build di Windows => menghasilkan `.exe`
- Build di macOS => menghasilkan binary/mac app (bukan `.exe`)

## Catatan

- Jika SmartScreen muncul warning, itu normal untuk app unsigned.
- Jika ingin icon custom, tambahkan argumen `--icon path\\to\\icon.ico` pada script build.
- Dependensi runtime sudah diambil dari `requirements.txt` + `pyinstaller`.

## Build Otomatis via GitHub Actions

Workflow sudah disiapkan di:
- `.github/workflows/build-exe.yml`

Cara pakai:
1. Push project ke GitHub.
2. Buka tab **Actions**.
3. Pilih workflow **Build FinTrack EXE**.
4. Klik **Run workflow**.
5. Setelah selesai, buka run tersebut lalu download artifact `FinTrack-windows-exe`.

Isi artifact:
- `FinTrack.exe`
- `FinTrack.spec`
