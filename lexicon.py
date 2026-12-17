"""Hand-authored Korean sentiment lexicon. Entries are surface forms or stems."""

POSITIVE = """
좋 훌륭 멋지 예쁘 아름답 귀엽 즐겁 재밌 재미있 웃기 유쾌 행복 기쁘 감동 감격 만족
대단 최고 편안 따뜻 친절 찬란 환상 완벽 놀랍 흥미 흥미롭 신나 반갑 흐뭇 달콤 설레
든든 믿음 고맙 감사 사랑 애정 응원 박수 칭찬 호감 웃음 미소 명작 걸작 수작 탁월
인상적 독창 신선 탄탄 쫄깃 짜릿 훈훈 울림 여운 공감 충실 깔끔 안정 매력 몰입
푹빠지 숨막히 재미 감탄 환희 눈부시 고급 우수 훤하 시원 개운 산뜻 상쾌 편리 간편
유익 알차 뿌듯 훌훌 정겹 포근 성실 정직 무난 무해 맑 영리 똑똑 역동 유려 세련
섬세 부드럽 훌쩍 반짝 용기 용감 호쾌 기특 웅장 다채 심쿵 울컥 찬사 강추 추천
만점 명품 경쾌 활기 풍부 풍성 풍요 정성 친근 초롱 희망 낭만 그립 반전 꿀잼
"""
NEGATIVE = """
싫 나쁘 별로 지루 재미없 잼없 졸리 끔찍 최악 졸작 망작 허접 형편없 한심
짜증 화나 불쾌 실망 불만 불편 어설프 억지 엉성 어이없 황당 난해 답답
무섭 잔인 역겹 혐오 더럽 거북 지겹 진부 유치 오글거리 식상 뻔하 식겁 불안
위험 끔찍하 징그럽 불친절 짜증나 후회 개탄 분노 비난 욕설 속상 슬프 비참
절망 좌절 외롭 쓸쓸 눈물겹 칙칙 음침 밋밋 단조롭 메마르 썰렁 무책임 무례
귀찮 번거롭 허술 실패 손해 피해 사기 사납 버겁 불리 부족 아쉽 무섭다
가엾 비겁 야비 얄밉 끔찍스럽 무의미 난잡 무섭네 촌스럽 기괴 피곤 피로 괴롭
고통 끔찍함 결함 허무 불합리 모욕 가식 심심 실수 한숨 비통 낭비 손상 실패작
불량 무성의 헛웃음 실망스럽 막장 억울 지저분 무섭고 불쌍 불편했 재미없음
"""
# Film-review vocabulary added for this task and kept separate from general affect.
FILM_POSITIVE = """
명연기 인생영화 재관람 정주행 몰입감 연기력 영상미 연출력 연출미 서사력 긴장감
꿀명작 감동작 추천작 수작급 극찬 역대급 인생작 보석같 명장면 명대사 팬심 미장센 호연
"""
FILM_NEGATIVE = """
발연기 용두사미 개연성부족 캐붕 억지설정 작붕 혹평 악평 혹사 노잼 졸작급
신파 과잉연출 저질연기 전개붕괴 결말붕괴 파워인플레 작위적 설정오류 똥망 망작급
"""


def build_lexicon():
    result = dict.fromkeys(POSITIVE.split(), 1.0)
    result.update(dict.fromkeys(NEGATIVE.split(), -1.0))
    result.update(dict.fromkeys(FILM_POSITIVE.split(), 1.4))
    result.update(dict.fromkeys(FILM_NEGATIVE.split(), -1.4))
    return result


LEXICON = build_lexicon()
