import streamlit as st
import requests
import pandas as pd

# 페이지 설정
st.set_page_config(page_title="네이버 최저가 검색기", layout="wide")

st.title("🛒 네이버 쇼핑 실시간 최저가 검색기")
st.write("키워드를 입력하면 네이버 쇼핑에서 가장 저렴한 상품을 찾아줍니다.")

# 사이드바에서 API 키 입력 (보안을 위해)
with st.sidebar:
    st.header("설정")
    client_id = st.text_input("Naver Client ID", type="password")
    client_secret = st.text_input("Naver Client Secret", type="password")
    st.info("네이버 개발자 센터에서 발급받은 키를 입력하세요.")

# 검색어 입력
query = st.text_input("어떤 상품을 찾으시나요?", placeholder="예: 아이폰 16, 캠핑 의자")

if st.button("최저가 검색 시작"):
    if not client_id or not client_secret:
        st.error("API 키를 먼저 입력해 주세요!")
    elif not query:
        st.warning("검색어를 입력해 주세요.")
    else:
        # 네이버 쇼핑 API 호출
        url = f"https://openapi.naver.com/v1/search/shop.json?query={query}&display=20&sort=sim"
        headers = {
            "X-Naver-Client-Id": client_id,
            "X-Naver-Client-Secret": client_secret
        }

        with st.spinner('최신 가격 정보를 가져오는 중...'):
            response = requests.get(url, headers=headers)

            if response.status_code == 200:
                data = response.json()
                items = data.get('items', [])

                if items:
                    # 데이터 가공
                    df = pd.DataFrame(items)
                    # 가격 숫자로 변환 및 불필요한 태그 제거
                    df['lprice'] = pd.to_numeric(df['lprice'])
                    df['title'] = df['title'].str.replace('<b>', '').str.replace('</b>', '')
                    
                    # 가격순 정렬
                    df = df.sort_values(by='lprice', ascending=True)

                    # 결과 출력
                    for _, row in df.iterrows():
                        col1, col2 = st.columns([1, 4])
                        with col1:
                            st.image(row['image'], width=150)
                        with col2:
                            st.subheader(row['title'])
                            st.write(f"**가격:** {format(int(row['lprice']), ',')}원")
                            st.write(f"**판매처:** {row['mallName']}")
                            st.link_button("상품 보러가기", row['link'])
                        st.divider()
                else:
                    st.warning("검색 결과가 없습니다.")
            else:
                st.error(f"API 호출 실패 (에러 코드: {response.status_code})")
