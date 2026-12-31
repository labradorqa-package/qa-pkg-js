# qa-pkg-js

JavaScript 패키지 매니저별로 분석 결과가 맞는지 확인하는 시드입니다. 일부러 취약한 버전을 넣었으니 실제 서비스에 쓰지 마세요.

## 폴더

| 폴더 | 잠금 파일 | lodash 버전 |
| --- | --- | --- |
| npm-lock-v3 | package-lock.json (v3) | 4.17.20 |
| npm-lock-v1 | package-lock.json (v1) | 4.17.19 |
| npm-shrinkwrap | npm-shrinkwrap.json | 4.17.15 |
| npm-nolock | 없음 | 4.17.14 |
| yarn-classic | yarn.lock (v1) | 4.17.11 |
| yarn-berry | yarn.lock (berry) | 4.17.13 |
| pnpm | pnpm-lock.yaml | 4.17.5 |
| bun | bun.lock | 4.17.10 |

lodash 버전이 폴더마다 달라서 결과만 보고 어느 폴더에서 나왔는지 알 수 있습니다.

잠금 파일이 있는 폴더는 `package.json` 에 `^` 범위를, 잠금 파일에 낮은 버전을 적었습니다. 결과가 표의 버전보다 높으면 잠금 파일을 읽지 않은 것입니다.

## 폴더마다 나와야 하는 패키지

- lodash: 직접 넣은 패키지, 취약
- @sideway/formula 3.0.0: 이름에 @ 가 붙는 패키지, 취약
- mkdirp 0.5.1: 직접 넣은 패키지, 정상
- minimist 0.0.8: mkdirp 가 끌어오는 하위 패키지, 취약
- is-number 7.0.0: 직접 넣은 패키지, 정상
- ansi-regex 5.0.0: 개발용 패키지, 취약. 개발용 제외로 분석하면 나오지 않아야 합니다.

전체 정답은 `expected.json` 에 있습니다. 취약 여부는 2026-12-31 OSV 조회 기준입니다.

## 결과 대조

    python3 tools/check.py <스캔 결과 zip 또는 libraryOutput.json>
    python3 tools/check.py <개발용 제외 스캔 결과> --no-dev

## 다시 만들기

`python3 tools/generate.py [폴더명]` 을 실행한 뒤 생긴 `node_modules` 와 `yarn-berry/.yarn` 은 지웁니다.
