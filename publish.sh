#!/bin/sh
# seller-margin-calc GitHub Pages 배포 스크립트
# 사용법: sh /workspace/seller-margin-calc/publish.sh
# 저장소(raylee123456/seller-margin-calc)가 존재하면 push → Pages 활성화 → URL 응답 확인까지 수행한다.
set -u
OWNER=raylee123456
REPO=seller-margin-calc
URL="https://$OWNER.github.io/$REPO/"
cd "$(dirname "$0")" || exit 1

echo "== 1) 저장소 확인 =="
if ! gh api "repos/$OWNER/$REPO" >/dev/null 2>&1; then
  echo "BLOCKED: $OWNER/$REPO 저장소가 없습니다."
  echo "  Pickle의 GitHub 연결에는 저장소 생성(administration) 권한이 없어 API로 만들 수 없습니다."
  echo "  다음 주소에서 공개 저장소를 한 번 만들어 주세요: https://github.com/new?name=$REPO&visibility=public"
  exit 2
fi
echo "OK: 저장소 있음 — https://github.com/$OWNER/$REPO"

echo "== 2) main 브랜치 push =="
git push -u origin main || { echo "FAIL: push 실패"; exit 3; }
echo "OK: push 완료"

echo "== 3) GitHub Pages 활성화 (main / 루트) =="
if gh api "repos/$OWNER/$REPO/pages" >/dev/null 2>&1; then
  echo "OK: Pages 이미 활성화됨"
else
  if printf '{"source":{"branch":"main","path":"/"}}' | gh api -X POST "repos/$OWNER/$REPO/pages" --input - >/tmp/pages.json 2>/tmp/pages.err; then
    echo "OK: Pages 활성화 요청 성공"
  else
    echo "PENDING: API로 Pages를 켤 수 없습니다 (저장소 관리자 권한 필요)."
    echo "  https://github.com/$OWNER/$REPO/settings/pages 에서 Branch: main, 폴더: / (root) → Save"
    cat /tmp/pages.err 2>/dev/null | head -3
  fi
fi

echo "== 4) 공개 URL 응답 확인 ($URL) =="
i=1
while [ "$i" -le 20 ]; do
  CODE=$(curl -s --max-time 10 -o /dev/null -w '%{http_code}' -L "$URL")
  echo "  시도 $i: HTTP $CODE"
  if [ "$CODE" = "200" ]; then
    echo "DONE: $URL (HTTP 200)"
    exit 0
  fi
  i=$((i + 1))
  sleep 15
done
echo "TIMEOUT: 아직 200이 아닙니다. Pages 빌드가 끝난 뒤 다시 확인하세요: curl -I -L $URL"
exit 4
