        with urllib.request.urlopen(request, timeout=30) as response:
            return json.load(response)
    except urllib.error.HTTPError as exc:
        print(f"Meta API 오류: HTTP {exc.code}")
        # API 응답 전체를 출력하지 않고 문제 진단에 필요한 코드만 출력합니다.
        # 비밀 토큰이나 사용자 데이터가 로그에 노출되지 않도록 합니다.
        try:
            payload = json.loads(exc.read().decode("utf-8"))
            detail = payload.get("error", {})
            if isinstance(detail, dict):
                for field in ("type", "code", "error_subcode", "is_transient"):
                    if field in detail:
                        print(f"Meta 오류 {field}: {detail[field]}")
            else:
                print("Meta 오류 응답 형식을 확인할 수 없습니다.")
        except (ValueError, UnicodeDecodeError):
            print("Meta 오류 응답을 분석할 수 없습니다.")
        raise RuntimeError(
            "Instagram API 요청 실패. 위의 Meta 오류 번호를 확인하세요."
        ) from None


def fetch_posts():
    fields = (
        "id,caption,media_type,media_url,"
        "thumbnail_url,permalink,timestamp"
    )
    url = f"{BASE_URL}/{IG_ACCOUNT_ID}/media"
    params = {"fields": fields, "limit": 20}
    result = api_request(url, params)
    posts = []

    for item in result.get("data", []):
        image = item.get("thumbnail_url") or item.get("media_url")
        link = item.get("permalink")
        if not image or not link:
            continue
        posts.append({
            "id": item.get("id"),
            "image": image,
            "link": link,
            "type": item.get("media_type"),
            "caption": (item.get("caption") or "")[:150],
            "timestamp": item.get("timestamp")
        })
    return posts


def main():
    print("Instagram 게시물 조회 시작")
    posts = fetch_posts()
    if not posts:
        raise RuntimeError(
            "표시 가능한 게시물이 없습니다. 기존 feed.json은 유지합니다."
        )
    feed = {
        "account": "dotorybasket",
        "updated_at": datetime.now(timezone.utc).isoformat(),
        "posts": posts
    }
    Path("feed.json").write_text(
        json.dumps(feed, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8"
    )
    print(f"성공: 게시물 {len(posts)}개 저장")


if __name__ == "__main__":
    main()
