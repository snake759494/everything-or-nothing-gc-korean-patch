# 007 에브리씽 오어 낫씽 GameCube 한글패치

GameCube 일본판 **007 에브리씽 오어 낫씽(007 - Everything or Nothing, GENJ13)**용 비공식 한국어 패치입니다. 일본어로 나오던 게임 안 문장을 한국어로 바꾸고, 동영상과 컷신에 한국어 자막을 넣었습니다.

- **대사·문장:** 메뉴, 미션 목표, 힌트, HUD, 컷신 자막, 드라이빙 미션, 멀티플레이, 크레딧 직함 등 고유 문장 2,395개와 메모리 카드 메시지 35개를 직접 번역했습니다.
- **자막:** 일본판에서 꺼져 있던 컷신 자막을 켜고 한국어 문장 52개를 채웠습니다. 동영상 15편(오프닝 포함)에는 한국어 자막을 영상에 직접 입혔습니다.
- **글꼴:** 액션 파트 50개 맵의 글꼴과 드라이빙 파트 글꼴에 한글을 넣었습니다(나눔스퀘어네오).
- **실행 파일 수정:** action.dol 자막 항상 표시, driving.dol 내장 글꼴 교체와 자막 설정 고정
- **그림 글자:** 타이틀 메뉴의 컨트롤러 설명 라벨

현재 배포판은 **v1.6 (2026-11-28)**입니다.

[패치 다운로드](https://github.com/snake759494/everything-or-nothing-gc-korean-patch/releases/latest) · [기술 설명](docs/TECHNICAL.md) · [재빌드](docs/BUILD.md) · [변경 기록](CHANGELOG.md) · [권리 안내](RIGHTS.md)

![동영상 자막](docs/images/01_movie.png)

릴리즈에 첨부한 파일은 한글패치 **EverythingOrNothing_KR_v1.6.xdelta** 하나입니다.

저장소에는 제작 소스와 한국어 번역만 공개합니다. 다음 파일은 넣지 않았습니다.
- 원본 디스크 이미지와 패치를 적용한 디스크 이미지
- 게임에서 추출한 파일
- 일본어 원문
- 글꼴 파일과 외부 실행 파일

GitHub가 자동으로 만드는 Source code ZIP/TAR는 저장소 소스를 압축한 것이며, 게임 파일이 아닙니다.

## 게임 소개 및 대상 버전

『007 에브리씽 오어 낫씽』은 EA 레드우드 쇼어스가 개발하고 일렉트로닉 아츠가 2003~2004년에 발매한 3인칭 액션 게임입니다. 일본판은 2004년에 EA가 발매했습니다. 피어스 브로스넌이 제임스 본드를 연기했고, 윌렘 대포, 하이디 클룸, 존 클리스, 주디 덴치 등이 목소리와 모습으로 출연합니다. 나노 기술을 손에 넣은 전 KGB 요원 디아블로의 음모를 쫓아 이집트, 페루, 뉴올리언스, 모스크바를 누비며, 총격전·잠입·로프 하강 같은 액션 미션과 자동차·오토바이 드라이빙 미션이 번갈아 나옵니다.

이 패치는 **일본판 GENJ13**에만 적용됩니다. 파일 이름보다 아래 표의 크기와 해시가 맞는지가 중요합니다.

## 적용할 원본

| 항목 | 값 |
| --- | --- |
| 게임 ID | GENJ13 |
| 원본 형식 | 수정되지 않은 일본판 GameCube 디스크 ISO (1,459,978,240 바이트) |
| **원본 ISO MD5** | `703522b936e28c37b964e27feec79a01` |
| (참고) RVZ로 받은 경우 RVZ MD5 | `b89c432c6506e1df2d7d3fc5e7bfaa89` |
| xdelta 파일 크기 | 101,318,271 바이트 |
| xdelta SHA-256 | `48ddb4368bdb41680861cb6964448378afbb09b0c2e67e965f97b24a68fa6047` |
| 적용 결과 ISO 크기 | 1,459,978,240 바이트 |
| 적용 결과 ISO MD5 | `a50a1ec324f6e0ca6dec8db14dfe2176` |
| 적용 결과 ISO SHA-1 | `7af0e40479eb85556d060636eb5a175f9827c6b1` |
| 적용 결과 ISO SHA-256 | `4cb5bf9d71bbe6c9d06c00130730b8fd5eb78bb7e53b0be4499119f8857e9644` |

원본 게임 파일은 사용자가 직접 준비해야 합니다.

## 패치 적용 방법

### 1. RVZ·GCZ·CISO를 ISO로 바꾸기

xdelta는 **압축하지 않은 ISO**에만 적용됩니다. 원본이 RVZ 등 압축 형식이면 먼저 Dolphin에서 ISO로 바꿉니다.

1. Dolphin 게임 목록에서 게임을 우클릭하고 **파일 변환**을 고릅니다.
2. 형식을 **ISO**로 정하고 변환합니다. 이때 "쓰레기 데이터 제거"는 끄세요. 켜면 해시가 달라집니다.

명령줄에서는 다음과 같이 합니다.

```powershell
.\DolphinTool.exe convert -i '.\007 - Everything or Nothing (Japan).rvz' -o '.\007 - Everything or Nothing (Japan).iso' -f iso
```

### 2. 해시 확인

```powershell
Get-FileHash -Algorithm MD5 -LiteralPath '.\007 - Everything or Nothing (Japan).iso'
```

위 표와 다르면 적용을 중단하세요.

### 3. xdelta UI로 적용

1. 릴리즈에서 `EverythingOrNothing_KR_v1.6.xdelta`를 받습니다.
2. xdelta3 패치를 지원하는 도구에서 **Apply Patch** 기능을 엽니다.
3. **Patch**에는 xdelta 파일을, **Source File**에는 해시가 일치하는 원본 `.iso`를 선택합니다.
4. **Output File**에는 새 파일 이름을 지정합니다(예: `007 - Everything or Nothing (Japan) (Korean).iso`).

xdelta는 호환성을 위해 압축 없이 만들었습니다. xdelta 자체는 [공식 프로젝트](https://github.com/jmacd/xdelta)를 참고하세요.

### 명령줄로 적용

```powershell
.\xdelta3.exe -d -s '.\007 - Everything or Nothing (Japan).iso' '.\EverythingOrNothing_KR_v1.6.xdelta' '.\007 - Everything or Nothing (Japan) (Korean).iso'
```

### 4. 게임 실행

Dolphin에서 바로 실행하면 됩니다. 음성은 원래대로 일본어이고, 화면 글자와 자막이 한국어로 나옵니다.

## 스크린샷

| | |
| --- | --- |
| ![동영상 자막](docs/images/01_movie.png) | ![컷신 자막](docs/images/02_cutscene.png) |
| ![무전 자막](docs/images/03_radio.png) | ![튜토리얼](docs/images/04_tutorial.png) |
| ![HUD](docs/images/05_hud.png) | ![일시정지 메뉴](docs/images/06_pause.png) |

## 번역하지 않은 부분

- 일본어 음성
- 회사·게임 타이틀 로고, 로고 이미지 속 가타카나
- 디스크 읽기 오류 같은 시스템 메시지
- 크레딧의 사람 이름과 회사명

## 알려진 한계

- Dolphin에서 액션 미션 24개, 드라이빙 미션 10개, 보너스 모드 4개, 결과·보상·세이브 화면, 동영상 15편을 확인했습니다. 미션은 메모리를 고쳐 바로 시작하는 방식으로 들어가 확인했고, 처음부터 끝까지 이어서 플레이하지는 않았습니다.
- 드라이빙 미션 종료 컷신(DIV 동영상) 중 일부는 일본어 대사가 있지만, 원본 디스크에 어떤 언어로도 자막 데이터가 없어 자막이 나오지 않습니다.
- 2인 협동 모드는 메뉴 화면까지만 확인했습니다.
- 실기 GameCube에서의 동작은 확인하지 못했습니다.

진행이 멈추거나 글자가 깨지는 곳이 있으면 이슈로 알려 주세요. 스크린샷과 장소를 함께 올려 주시면 빨리 고칠 수 있습니다.

## 재빌드

[docs/BUILD.md](docs/BUILD.md)를 참고하세요.
