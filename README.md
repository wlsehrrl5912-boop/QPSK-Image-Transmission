# QPSK Image Transmission Lab
## 해밍 코드 (7,4)의 이미지 오류 정정과 에너지-전송량 절충 분석

- GitHub 저장소: https://github.com/wlsehrrl5912-boop/QPSK-Image-Transmission
- 과목: 소프트웨어랩 EE370 (2026-2)
- 연계: 2강 BMP, 5강 랜덤, 6강 QPSK(핵심). 4강 행렬 연산은 해밍 코드 구현에 확장 응용. Git·GitHub는 개발 관리 도구.


## 목적
원본 흑백 이미지의 픽셀 비트를 QPSK로 전송하는 복소 기저대역 AWGN 시뮬레이터이다. 해밍 코드 (7,4) 적용 전후의 BER과 PSNR을 비교하며, 동일 전송 비트 에너지와 동일 정보 비트 에너지라는 두 조건을 분리한다. 실제 무선/음향 전송은 수행하지 않았다. BMP 헤더는 보내지 않고 수신 측이 이미지 크기를 이미 알고 있다고 가정한다. Pillow로 BMP 입출력 및 흑백 변환을 수행한다.

## 개발 환경
- 운영체제: Windows
- 실행 환경: Google Colab
- 프로그래밍 언어: Python 3
- 개발 관리 도구: GitHub
- 주요 라이브러리: NumPy, Matplotlib, Pillow
- 제공된 실험 결과의 재현 검증 환경(AI 로컬 실행, 제출자의 Colab 환경과 구분): Python 3.13.5, NumPy 2.3.5, Matplotlib 3.10.8, Pillow 12.3.0, Linux. 세부 환경은 `results/environment.json`, 설치 조건은 `requirements.txt` 참조.


## 실행 방법
 Google Colab에서 독립 실행 코드를 실행하여 기본 검증 메시지 및 -2~10 dB BER 출력·그래프를 확인했다.

```bash
python -m pip install -r requirements.txt
python src/experiment.py --mode test
python src/experiment.py --mode experiment
python src/experiment.py --mode demo --db 4 --basis channel
python src/experiment.py --mode demo --db 4 --basis info
```

마지막 두 명령은 기본적으로 같은 `results/demo/`에 결과를 덮어쓴다. 별도로 보존할 경우 `--out results/demo_channel` 및 `--out results/demo_info`를 추가한다. `--image data/sample.bmp` 대신 본인 BMP/PNG 경로를 넣을 수 있으며, 흑백으로 변환된다. `--db`로 Eb/N0를 바꾼다. `--basis info`는 동일 정보 비트 에너지, `channel`은 동일 전송 비트 에너지 기준이다. 이미지 파일에 대한 디코더는 이미지 크기를 알고 있는 시뮬레이터이다.

Colab: `src/Colab_demo.ipynb`를 업로드하고 위에서 아래로 실행한다. 별도 ZIP 업로드가 필요 없다. 저장된 출력은 실제 로컬 Jupyter 실행 결과이며, 제출자가 앞서 Colab에서 확인한 BER 수치와 일치한다. 마지막 셀에서 결과 ZIP을 내려받을 수 있다. Colab 버전 확인: `import sys, numpy, matplotlib, PIL; print(sys.version, numpy.__version__, matplotlib.__version__, PIL.__version__)`.

## 데스크톱 GUI

`python src/gui.py`로 GUI를 실행한다. Tkinter가 설치된 데스크톱 Python 환경에서 신호 품질과 에너지 기준을 바꾸고 TRANSMIT을 눌러 결과를 확인할 수 있다. GUI는 매 실행 시드가 증가하여 정량 실험의 고정 시드 수치와 달라질 수 있다. Colab에서는 GUI 대신 노트북을 사용한다.

## 코드 구조
- `src/modem.py`: 해밍 생성/검사 행렬, 신드롬 복호, Gray QPSK 변복조, AWGN.
- `src/experiment.py`: 원본 BMP 생성/읽기, 복원, BER/PSNR 계산, 실험 및 그래프 생성, 단위 검증.
- `src/gui.py`: 동일 통신 엔진을 호출하는 데스크톱 시연 GUI (Linux 가상 디스플레이에서 동작 검증).
- `src/Colab_demo.ipynb`: 노트북 데모와 재현 절차.
- `data/sample.bmp`: 코드가 직접 생성한 96×96 테스트 이미지(외부 이미지 미사용).
- `results/ber.csv`: 각 조건별 100만 정보 비트, 7개 Eb/N0 지점, 3개 방식 결과와 오류 개수.
- `results/image_metrics.csv`: 0/4/8 dB, 두 에너지 기준의 이미지 실험 지표.
- `results/ber_curve.png`, `constellation.png`, `image_*/*`: 실제 생성 그래프 및 BMP 복원 파일.
- `results/run_log.txt`, `environment.json`: 실행 로그 및 환경.

## 이론과 비교 조건
QPSK 심볼 s=((1-2bI)+j(1-2bQ))/sqrt(2), Es=1. 각 축의 부호로 비트를 판정한다. 무부호 Gray QPSK의 이론 BER은 0.5 erfc(sqrt(Eb/N0)). 해밍 코드에서 4개 정보 비트에 3개 패리티 비트를 추가하여 부호율 R=4/7, 전송량 1.75배. 수신 코드워드 r에 대해 rH^T (mod 2)의 세 비트로 단일 오류 위치를 구한다. 두 개 이상 오류는 정정 보장 없음.

복소 AWGN 각 축 표준편차: 동일 정보 비트 에너지 기준 sigma=sqrt(1/(4R gamma)), gamma=10^(dB/10), 무부호 R=1. 동일 전송 비트 에너지 기준은 양쪽 모두 sigma=sqrt(1/(4 gamma))이며 부호화 시 정보 비트당 에너지 1.75배(약 2.43 dB) 및 심볼 수가 증가한다. 이 두 실험을 같은 의미로 해석하면 안 된다. 비교는 동일 심볼률 가정이며, 대역폭/시간/실제 하드웨어는 직접 모델링하지 않는다.

## 실제 결과 요약
| Eb/N0 | 무부호 BER | 해밍(전송 비트 기준) | 해밍(정보 비트 기준) |
|---:|---:|---:|---:|
| 0 dB | 7.8746% | 4.3953% | 11.9514% |
| 4 dB | 1.2511% | 0.1410% | 1.6027% |
| 8 dB | 0.0182% | 0.0000% (0/1,000,000) | 0.0140% |

4 dB 이미지 실험: 원본 73,728비트. 동일 전송 비트 에너지 기준에서 무부호 BER 1.2980%, PSNR 24.02 dB; 해밍 BER 0.1438%, PSNR 32.43 dB. 이미지 BER 감소율 88.92%, PSNR +8.41 dB로 계획서 목표(50% 이상 감소, 3 dB 이상 향상)를 충족한다. 동일 정보 비트 에너지 기준 해밍 BER 1.6005%, PSNR 22.55 dB. 4 dB 무작위 비트 실험에서 해밍 BER 감소율 88.73%(전송 비트 기준). 반면 동일 정보 에너지에서는 낮은 Eb/N0의 성능이 악화된다. 다중 오류와 정정 실패, 부호율에 따른 에너지 분배가 원인이다.

### 검증 및 한계
- G H^T=0 확인, 16개 모든 메시지 × 7개 단일 오류(112건) 정정 확인, QPSK 홀수 패딩 및 무잡음 BMP 완전 복원 확인.
- 5회 × 200,000비트/지점, 7지점, 방식별 총 7,000,000 정보 비트. 무부호 이론값과 최대 절대 BER 차이 0.000306 미만으로 목표 0.001 충족.
- 0 오류는 유한 표본에서의 관측이며 실제 BER 0이라는 뜻이 아니다. 그래프는 표시 편의상 1/N 위치에 빈 삼각형 표시. 8~10 dB처럼 오류가 희소한 영역에서는 더 많은 시행이 필요하다.
- PSNR은 비트 위치에 따라 달라진다. 상위 비트 오류가 픽셀 밝기에 더 큰 영향을 준다. 이미지 예시는 단일 시드이며 모든 이미지에 일반화할 수 없다.
- 수신 동기, 주파수 오차, 페이딩, 다중 경로, 실제 통신 장비 및 헤더 보호 미구현. 향후 프레임 동기, CRC 및 연판정 복호, 반복 이미지 검증으로 확장.

## AI 활용 내역
- 도구: ChatGPT. 사용 목적: 주제 기획, Python 소스 초안, 실험 설계(에너지 비교 기준 분리)
- 요청 요지: 소프트웨어랩 기말 Term Project에서 강의 연계를 만족하는 프로젝트 구현 및 정량적 결과 분석.
- AI 환경에서 실제 검증: G H^T=0, 112가지 단일 오류 정정, QPSK 패딩, 무잡음 BMP 왕복 및 몬테카를로 실행. 실제 로그·CSV 포함. 결과 수치는 실행 출력에서 산출함.
- 제출자 검증: Google Colab에서 직접 독립 실행 코드를 실행하고 기본 기능 검증 완료 메시지, BER 수치 및 그래프를 확인했다. GitHub 저장소를 생성했다. 최종 노트북의 Colab 실행, 이미지 출력 확인, 파일 업로드. 계획서의 연계 강의 표현을 2·5·6강 중심으로 직접 정리했다.

## 참고자료
- 소프트웨어랩 강의자료 2강 BMP, 5강 랜덤, 6강 QPSK (제출 계획서에 기재된 강의 연계). 4강의 행렬 연산 개념은 해밍 코드에 확장 응용했다. 
- 소프트웨어랩 Term Project 안내자료 통합본(2026-2): 과제 주제, 제출 규격, 평가 기준.
- 사용 라이브러리 공식 문서: https://numpy.org/doc/ , https://matplotlib.org/stable/ , https://pillow.readthedocs.io/ (추가 참고용). 외부 코드·이미지를 복제하지 않았다.
