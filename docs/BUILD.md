# 재빌드

## 준비물

- Python 3.11 이상, `pip install pillow`
- Git for Windows의 bash
- Dolphin의 `DolphinTool.exe`
- FFmpeg (동영상 자막 입히기)
- 원본 일본판 GENJ13 디스크(RVZ 또는 ISO). ISO로 바꿨을 때 MD5가 README 표의 값이어야 합니다.
- 나눔스퀘어네오 bRg·cBd·dEb(`docs/FONT_CREDITS.md`)를 저장소 최상위에 둡니다.
- VID1 디코더 [VID1-Preservation](https://github.com/niemasd/VID1-Preservation)을 `tools/ext_src/VID1-Preservation`에 둡니다.
- (배포 파일을 만들 때) xdelta3

스크립트 맨 위의 `ROOT` 경로를 자기 폴더에 맞게 고칩니다.

## 순서

```bash
DolphinTool.exe convert -i '007 - Everything or Nothing (Japan).rvz' -o work/orig.iso -f iso
DolphinTool.exe extract -i work/orig.iso -o work/ext
mkdir -p work/tr && cp text/*.json work/tr/
cd tools/py
# work/ja_unique.json : 맵·로케일에서 뽑은 일본어 고유 문장 목록(번역 번호의 기준, 배포하지 않음)
python build.py all          # 로케일·글꼴·맵 교체, action.dol / driving.dol 수정 → work/out
python movie_sub.py          # 동영상 15편에 한국어 자막 입히기 → work/out
python mkiso.py ../../work/patched.iso   # FST·boot.dlf 재배치 후 ISO 작성
```

## 배포 파일 만들기

```bash
xdelta3 -e -0 -S none -s work/orig.iso work/patched.iso EverythingOrNothing_KR_v1.6.xdelta
```

결과 ISO의 MD5가 README 표의 값(`a50a1ec324f6e0ca6dec8db14dfe2176`)과 같으면 배포판과 같은 결과입니다.

## 확인용 도구

`tools/emu.py`, `tools/dsu.py`는 Dolphin을 띄우고 가상 패드(DSU)로 조작하며 화면을 캡처합니다. `tools/g.py`는 입력 후 캡처, `tools/mem.py`는 에뮬레이터 메모리 읽기·쓰기(미션 테이블을 바꿔 원하는 미션 바로 시작), `tools/sstate.py`는 상태 저장 파일에서 메모리를 꺼냅니다. Dolphin은 `tools/Dolphin/`에 둡니다.
