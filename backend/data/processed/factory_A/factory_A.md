## Semiconductor Process Operation Manual

## Factory A - 안정성 중시형 (Stability-Oriented)

균일한 품질 유지와 공정 안정성을 최우선으로 하는 공정 라인입니다.

문서 생성일: 2026-02-18

## 1 전공정 (Front-End Process)

| 공정 단계                         | 주요 장비       | 공정 조건            | 세부 설명                 |
|-----------------------------------|-----------------|----------------------|---------------------------|
| 산화 (Oxidation)                  | TEL Alpha-8SE   | 1000 °C, O₂, 30분    | 실리콘 표면 절연막 형성   |
| 포토리소그래피 (Photolithography) | Nikon NSR-S630D | 193 nm DUV, 4X 축소  | 감광막 노광 및 현상       |
| 식각 (Etching)                    | LAM 2300        | 플라즈마 CF₄ 30 sccm | 패턴 정의를 위한 식각     |
| 이온주입 (Ion Implantation)       | Axcelis GSD HE  | B 40 keV / As 80 keV | 도핑으로 전기적 특성 제어 |
| 증착 (CVD)                        | ASM Eagle XP8   | Si₃N₄ 500 nm         | 절연층 증착               |
| CMP                               | AMAT Mirra      | 압력 3 psi, RPM 80   | 층간 평탄화               |
| 금속배선 (Metallization)          | AMAT Endura     | Al-Cu 0.5 µm         | 신호전달용 금속배선 형성  |

## 전공정 상세 설명

산화 (Oxidation)

실리콘 표면 절연막 형성. 산화 두께의 균일성이 소자 신뢰성을 결정함.

포토리소그래피 (Photolithography)

감광막에 회로 패턴을 전사. 노광 파라미터 제어가 해상도에 결정적.

식각 (Etching)

플라즈마를 이용해 불필요한 층 제거. 이방성 식각을 통해 미세 패턴 형성.

이온주입 (Ion Implantation)

반도체에 도펀트를 주입하여 전기적 특성 제어. 에너지/도즈 제어 중요.

증착 (CVD)

기체 화합물을 분해해 절연막 증착. 온도·가스 유량 제어로 막 균일도 확보.

CMP

기계적 연마로 표면 평탄화. 슬러리 입자 크기와 패드 압력 제어 중요.

금속배선 (Metallization)

Al-Cu 금속층 증착 후 패터닝. 저저항 특성 유지 필수.

## 2 후공정 (Back-End Process)

| 공정 단계               | 주요 장비            | 공정 조건       | 세부 설명            |
|-------------------------|----------------------|-----------------|----------------------|
| 다이싱 (Dicing)         | Disco DFD6361        | Blade 20000 rpm | 웨이퍼 절단          |
| 본딩 (Bonding)          | Kulicke & Soffa 8030 | Au 와이어       | 칩과 리드프레임 연결 |
| 몰 딩 (Molding)         | Towa Y1E             | Epoxy 몰 드     | 칩 보호              |
| 전기적 테 스트 (E-Test) | Teradyne J750        | Function Test   | 기 능검 사           |
| 패 키징 (Packaging)     | ASE Line-200         | QFP             | 외 부 연결 패 키징   |

## 후공정 상세 설명

다이싱 (Dicing)

웨이퍼를 개별 다이로 분리. 블 레이드 속도와 냉 각수 제어가 중요.

본딩 (Bonding)

Au 와이어를 사용한 본딩으로 신뢰성 확보. 접 합 품질 은 온도/압력에 의 존 .

몰

딩 (Molding)

에 폭 시로 칩 보호. 몰 딩 수지의 점 도와 경 화 온도 관 리 필요.

전기적 테

스트 (E-Test) .

소자 특성 및 회로 기 능 을 검 사하여 불량 선 별

패 키징 (Packaging) 최 종 패 키 지화 과정으로, 외 부 연결 및 기계적 보호 수 행 .