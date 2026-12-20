import json, re

with open("2027_수시_합격자발표_현황-v8.html", "r", encoding="utf-8") as f:
    html = f.read()

# 1. Add Home link button next to 수시예비번호 찾아보기 in top-left-group
old_top_group = '''  <div class="top-left-group">
    <a class="yebi-shortcut-btn" href="https://hwangbujang-hub.github.io/HWANGBUJANG/susi-yebi-lookup.html" target="_blank" rel="noopener">
      <span>수시예비번호 찾아보기</span>
      <span class="ext-arrow" aria-hidden="true">↗</span>
    </a>
    <div class="top-status-left">
      <span class="status-dot" id="phaseDot"></span>
      <span id="phaseBannerText">최초 합격 발표 확인 기간 (~2026.12.18 23:59:59)</span>
    </div>
  </div>'''

new_top_group = '''  <div class="top-left-group">
    <a class="yebi-shortcut-btn" href="./" style="background:#191919;border-color:#191919;">
      <span>← 황부장 홈</span>
    </a>
    <a class="yebi-shortcut-btn" href="./susi-yebi-lookup.html" target="_blank" rel="noopener">
      <span>수시예비번호 찾아보기</span>
      <span class="ext-arrow" aria-hidden="true">↗</span>
    </a>
    <div class="top-status-left">
      <span class="status-dot" id="phaseDot"></span>
      <span id="phaseBannerText">최초 합격 발표 확인 기간 (~2026.12.18 23:59:59)</span>
      <span id="remoteSyncTag" style="margin-left:6px;font-size:11.5px;color:#15803d;font-weight:600;"></span>
    </div>
  </div>'''

assert old_top_group in html, "old_top_group not found"
html = html.replace(old_top_group, new_top_group, 1)

# 2. Update INITIAL_UNIVS with verified 12/17 status (고려대, 한국교원대, 상지대, 한림대, 이화여대, 가톨릭관동대 완료 등)
old_initial_block_start = html.find("const INITIAL_UNIVS = [")
old_initial_block_end = html.find("const INITIAL_GROUPS = [")
assert old_initial_block_start != -1 and old_initial_block_end != -1

updated_initial_js = '''const INITIAL_UNIVS = [
  // 신규 공지 및 오늘(12/17) 조기·정시 발표 (12/17 확인)
  { cat: 'new', badge: '신규 공지 게시', badgeCls: 'badge-new', region: '서울', name: '고려대학교', detail: '「2027학년도 수시모집 최초합격자 발표」 입학처 통합 공지사항 게시 (기존 예정일 12/18보다 조기 게시)', url: 'https://oku.korea.ac.kr' },
  { cat: 'new', badge: '오늘 10:00 발표', badgeCls: 'badge-new', region: '충북', name: '한국교원대학교', detail: '「2027학년도 수시모집 최초합격자 발표」 오늘(12/17) 10:00부터 조회 시작', url: 'https://www.knue.ac.kr' },
  { cat: 'new', badge: '오늘 14:00 조회', badgeCls: 'badge-new', region: '강원', name: '상지대학교', detail: '「2027학년도 수시모집 합격자 발표(한의예과·간호학과 포함)」 오늘(12/17) 14:00부터 조회 시작', url: 'https://www.sangji.ac.kr' },
  { cat: 'new', badge: '오늘 16:00 조회', badgeCls: 'badge-new', region: '강원', name: '한림대학교', detail: '「2027학년도 수시모집 최초합격자 발표 및 문서등록 안내」 공지 게시 (합격자 조회 오늘 16:00부터)', url: 'https://admission.hallym.ac.kr/admission/index.do' },

  // 오늘(12/17) 예정
  { cat: 'today', badge: '오늘 17:00 예정', badgeCls: 'badge-today', region: '서울', name: '이화여자대학교', detail: '고교추천, 미래인재(서류형), 논술, 예체능서류 전형 오늘(12/17) 17:00 발표 예정', url: 'https://admission.ewha.ac.kr' },

  // 내일(12/18) 예정
  { cat: 'tmrw', badge: '12/18 (금) 09:00', badgeCls: 'badge-tmrw', region: '경기', name: '한국항공대학교', detail: '수시 전 전형 최초 합격자 발표 예정', url: 'https://ibhak.kau.ac.kr' },
  { cat: 'tmrw', badge: '12/18 (금) 10:00', badgeCls: 'badge-tmrw', region: '서울', name: '성신여자대학교', detail: '학생부교과·종합, 논술우수자 등 수시 전형 발표 예정', url: 'https://admission.sungshin.ac.kr' },
  { cat: 'tmrw', badge: '12/18 (금) 10:00', badgeCls: 'badge-tmrw', region: '서울', name: '숭실대학교', detail: '학생부교과·종합, 논술우수자 등 수시 전형 발표 예정', url: 'https://iphak.ssu.ac.kr' },
  { cat: 'tmrw', badge: '12/18 (금) 14:00', badgeCls: 'badge-tmrw', region: '서울', name: '건국대학교', detail: '학생부교과·종합, 논술 등 수시 전형 발표 예정', url: 'https://enter.konkuk.ac.kr/main.do' },
  { cat: 'tmrw', badge: '12/18 (금) 14:00', badgeCls: 'badge-tmrw', region: '서울', name: '서울과학기술대학교', detail: '학생부교과·종합, 논술 등 수시 전형 발표 예정', url: 'https://admission.seoultech.ac.kr' },
  { cat: 'tmrw', badge: '12/18 (금) 14:00', badgeCls: 'badge-tmrw', region: '서울', name: '중앙대학교', detail: '학생부교과·종합, 논술 등 수시 전형 발표 예정', url: 'https://admission.cau.ac.kr/main.do' },
  { cat: 'tmrw', badge: '12/18 (금) 14:00', badgeCls: 'badge-tmrw', region: '서울', name: '한국외국어대학교', detail: '학생부교과·종합, 논술 등 수시 전형 발표 예정', url: 'https://adms.hufs.ac.kr/index.do' },
  { cat: 'tmrw', badge: '12/18 (금) 15:00', badgeCls: 'badge-tmrw', region: '강원', name: '강원대학교', detail: '수시 전 전형(일부 실기 제외) 발표 예정', url: 'https://admission.kangwon.ac.kr' },
  { cat: 'tmrw', badge: '12/18 (금) 15:00', badgeCls: 'badge-tmrw', region: '서울', name: '광운대학교', detail: '수시 전 전형(일부 실기 제외) 발표 예정', url: 'https://iphak.kw.ac.kr/main.php' },
  { cat: 'tmrw', badge: '12/18 (금) 15:00', badgeCls: 'badge-tmrw', region: '광주', name: '전남대학교', detail: '수시 전 전형(일부 실기 제외) 발표 예정', url: 'https://admission.jnu.ac.kr' },
  { cat: 'tmrw', badge: '12/18 (금) 15:00 이후', badgeCls: 'badge-tmrw', region: '대전', name: '충남대학교', detail: '수시 전 전형(일부 실기 제외) 15시 이후 발표 예정', url: 'https://ipsi.cnu.ac.kr' },
  { cat: 'tmrw', badge: '12/18 (금) 16:00', badgeCls: 'badge-tmrw', region: '서울', name: '가톨릭대학교', detail: '학생부교과·종합, 논술 등 잔여 전형 발표 예정', url: 'https://ipsi.catholic.ac.kr' },
  { cat: 'tmrw', badge: '12/18 (금) 16:00', badgeCls: 'badge-tmrw', region: '대구', name: '경북대학교', detail: '학생부교과·종합, 논술 등 수시 전형 발표 예정', url: 'https://ipsi1.knu.ac.kr' },
  { cat: 'tmrw', badge: '12/18 (금) 16:00', badgeCls: 'badge-tmrw', region: '부산', name: '부산대학교', detail: '학생부교과·종합, 논술 등 수시 전형 발표 예정', url: 'https://go.pusan.ac.kr' },
  { cat: 'tmrw', badge: '12/18 (금) 17:00', badgeCls: 'badge-tmrw', region: '서울', name: '국민대학교', detail: '수시 전 전형 및 잔여 전형 발표 예정', url: 'https://admission.kookmin.ac.kr' },
  { cat: 'tmrw', badge: '12/18 (금) 17:00', badgeCls: 'badge-tmrw', region: '서울', name: '덕성여자대학교', detail: '수시 전 전형 및 잔여 전형 발표 예정', url: 'https://www.duksung.ac.kr/iphak/main.do' },
  { cat: 'tmrw', badge: '12/18 (금) 17:00', badgeCls: 'badge-tmrw', region: '서울', name: '동덕여자대학교', detail: '수시 전 전형 및 잔여 전형 발표 예정', url: 'https://ipsi.dongduk.ac.kr' },
  { cat: 'tmrw', badge: '12/18 (금) 17:00', badgeCls: 'badge-tmrw', region: '서울', name: '서강대학교', detail: '수시 전 전형 발표 예정', url: 'https://admission.sogang.ac.kr/enter/html/main/index.asp' },
  { cat: 'tmrw', badge: '12/18 (금) 17:00 이후', badgeCls: 'badge-tmrw', region: '서울', name: '세종대학교', detail: '수시 전 전형 17시 이후 발표 예정', url: 'https://ipsi.sejong.ac.kr' },
  { cat: 'tmrw', badge: '12/18 (금) 17:00', badgeCls: 'badge-tmrw', region: '서울', name: '숙명여자대학교', detail: '수시 전 전형 발표 예정', url: 'https://admission.sookmyung.ac.kr/admission/html/main/main.asp' },
  { cat: 'tmrw', badge: '12/18 (금) 17:00', badgeCls: 'badge-tmrw', region: '충북', name: '충북대학교', detail: '수시 전 전형 발표 예정', url: 'https://ipsi.chungbuk.ac.kr' },
  { cat: 'tmrw', badge: '12/18 (금) 18:00', badgeCls: 'badge-tmrw', region: '서울', name: '경희대학교', detail: '수시 전 전형 및 잔여 전형 발표 예정', url: 'https://iphak.khu.ac.kr' },
  { cat: 'tmrw', badge: '12/18 (금) 18:00', badgeCls: 'badge-tmrw', region: '경기', name: '단국대학교', detail: '수시 잔여 전형 발표 예정 (논술우수자는 12/11 기발표)', url: 'https://ipsi.dankook.ac.kr/intro.html' },
  { cat: 'tmrw', badge: '12/18 (금) 18:00 이후', badgeCls: 'badge-tmrw', region: '서울', name: '서울대학교', detail: '수시 전 전형 18시 이후 발표 예정', url: 'https://admission.snu.ac.kr' },
  { cat: 'tmrw', badge: '12/18 (금) 18:00', badgeCls: 'badge-tmrw', region: '서울', name: '서울여자대학교', detail: '수시 전 전형 발표 예정', url: 'https://admission.swu.ac.kr' },
  { cat: 'tmrw', badge: '12/18 (금) 18:00', badgeCls: 'badge-tmrw', region: '서울', name: '연세대학교', detail: '수시 잔여 전형 발표 예정 (논술·국제인재·기회균형 등은 11/20 기발표)', url: 'https://admission.yonsei.ac.kr' },
  { cat: 'tmrw', badge: '12/18 (금) 시각 미기재', badgeCls: 'badge-tmrw', region: '경기', name: '가천대학교', detail: '12월 18일(금) 중 발표 예정', url: 'https://admission.gachon.ac.kr' },
  { cat: 'tmrw', badge: '12/18 (금) 시각 미기재', badgeCls: 'badge-tmrw', region: '서울', name: '동국대학교', detail: '12월 18일(금) 중 잔여 전형 발표 예정 (학교장추천인재 등은 12/1 기발표)', url: 'https://ipsi.dongguk.edu' },
  { cat: 'tmrw', badge: '12/18 (금) 시각 미기재', badgeCls: 'badge-tmrw', region: '서울', name: '서울시립대학교', detail: '12월 18일(금) 중 발표 예정 (조기발표 미실시 공지)', url: 'https://admission.uos.ac.kr' },
  { cat: 'tmrw', badge: '12/18 (금) 시각 미기재', badgeCls: 'badge-tmrw', region: '경기', name: '성균관대학교', detail: '12월 18일(금) 이전 발표 예정', url: 'https://admission.skku.edu' },
  { cat: 'tmrw', badge: '12/18 (금) 시각 미기재', badgeCls: 'badge-tmrw', region: '경기', name: '아주대학교', detail: '12월 18일(금) 중 발표 예정', url: 'https://www.iajou.ac.kr' },
  { cat: 'tmrw', badge: '12/18 (금) 시각 미기재', badgeCls: 'badge-tmrw', region: '인천', name: '인천대학교', detail: '12월 18일(금) 중 발표 예정', url: 'https://admission.inu.ac.kr/main.do' },
  { cat: 'tmrw', badge: '12/18 (금) 시각 미기재', badgeCls: 'badge-tmrw', region: '인천', name: '인하대학교', detail: '12월 18일(금) 중 발표 예정', url: 'https://admission.inha.ac.kr' },
  { cat: 'tmrw', badge: '12/18 (금) 시각 미기재', badgeCls: 'badge-tmrw', region: '서울', name: '한양대학교', detail: '12월 18일(금) 중 발표 예정', url: 'https://go.hanyang.ac.kr' },
  { cat: 'tmrw', badge: '12/18 (금) 시각 미기재', badgeCls: 'badge-tmrw', region: '서울', name: '홍익대학교', detail: '12월 18일(금) 중 발표 예정', url: 'https://admission.hongik.ac.kr/main' },

  // 기발표 완료 (12/16 이전 및 완료 확인 대학)
  { cat: 'done', badge: '발표 완료', badgeCls: 'badge-done', region: '강원', name: '가톨릭관동대학교', detail: '2027학년도 수시모집 최초 합격자 발표 완료', url: 'https://www.cku.ac.kr' },
  { cat: 'done', badge: '전 전형 완료 (12/3)', badgeCls: 'badge-done', region: '서울', name: '상명대학교', detail: '12월 3일(목) 수시 전 전형 최초 합격자 발표 완료', url: 'https://admission.smu.ac.kr' },
  { cat: 'done', badge: '전 전형 완료 (12/8)', badgeCls: 'badge-done', region: '서울', name: '명지대학교', detail: '12월 8일(화) 수시 전 전형 최초 합격자 발표 완료', url: 'https://iphak.mju.ac.kr' },
  { cat: 'done', badge: '일부 완료 (11/19)', badgeCls: 'badge-done', region: '경기', name: '경기대학교', detail: '11월 19일(목) 학교장추천, 농어촌학생, 기초생활수급자등선발 등 우선 발표 완료', url: 'https://enter.kyonggi.ac.kr/index.do' },
  { cat: 'done', badge: '일부 완료 (11/20)', badgeCls: 'badge-done', region: '서울', name: '연세대학교 (기발표 전형)', detail: '11월 20일(금) 논술, 국제인재, 기회균형, 특수교육대상자 등 우선 발표 완료', url: 'https://admission.yonsei.ac.kr' },
  { cat: 'done', badge: '일부 완료 (11/21)', badgeCls: 'badge-done', region: '서울', name: '고려대학교 (기발표 전형)', detail: '11월 21일(토) 특기자(체육교육과) 우선 발표 완료', url: 'https://oku.korea.ac.kr' },
  { cat: 'done', badge: '일부 완료 (11/25)', badgeCls: 'badge-done', region: '서울', name: '경희대학교 (기발표 전형)', detail: '11월 25일(수) 기회균형Ⅰ·Ⅱ 우선 발표 완료', url: 'https://iphak.khu.ac.kr' },
  { cat: 'done', badge: '일부 완료 (11/27)', badgeCls: 'badge-done', region: '서울', name: '가톨릭대학교 (기발표 전형)', detail: '11월 27일(금) 잠재능력우수자서류, 기회균형Ⅰ 등 우선 발표 완료', url: 'https://ipsi.catholic.ac.kr' },
  { cat: 'done', badge: '일부 완료 (12/1)', badgeCls: 'badge-done', region: '서울', name: '동국대학교 (기발표 전형)', detail: '12월 1일(화) 학교장추천인재 등 우선 발표 완료', url: 'https://ipsi.dongguk.edu' },
  { cat: 'done', badge: '일부 완료 (12/3)', badgeCls: 'badge-done', region: '서울', name: '이화여자대학교 (기발표 전형)', detail: '12월 3일(목) 미래인재(면접형), 고른기회, 사회기여자 우선 발표 완료', url: 'https://admission.ewha.ac.kr' },
  { cat: 'done', badge: '일부 완료 (12/11)', badgeCls: 'badge-done', region: '경기', name: '단국대학교 (기발표 전형)', detail: '12월 11일(금) 논술우수자 우선 발표 완료', url: 'https://ipsi.dankook.ac.kr/intro.html' },
  { cat: 'done', badge: '일부 완료 (12/15)', badgeCls: 'badge-done', region: '서울', name: '삼육대학교', detail: '12월 15일(화) 수능최저학력기준 적용 전형 발표 완료', url: 'https://ipsi.syu.ac.kr' },
  { cat: 'done', badge: '일부 완료 (12/16)', badgeCls: 'badge-done', region: '충남', name: '한국기술교육대학교', detail: '12월 16일(수) 교과전형·논술전형 발표 완료', url: 'https://www.koreatech.ac.kr' },
  { cat: 'done', badge: '일부 완료 (12/16)', badgeCls: 'badge-done', region: '서울', name: '한성대학교', detail: '12월 16일(수) 교과우수(수능최저학력기준 적용) 발표 완료', url: 'https://enter.hansung.ac.kr' }
];

'''

html = html[:old_initial_block_start] + updated_initial_js + html[old_initial_block_end:]

# 3. Add automatic remote sync with ./choohab-updates.json at the end of <script>
old_init_block = '''// Initialize
initVisitorStats();
renderHeroWatermark();
checkCutoffState();
setInterval(() => {
  checkCutoffState();
  renderInstantResults();
}, 1000);
renderTimetable();
renderInitialPills();
renderInitialContent();
renderTypePills();
renderRegionPills();
renderSuppContent();
</script>'''

new_init_block = '''// Live Remote Update Loader (syncs with ./choohab-updates.json on GitHub Pages)
async function loadRemoteUpdates() {
  try {
    const res = await fetch('./choohab-updates.json?t=' + Date.now(), { cache: 'no-store' });
    if (!res.ok) return;
    const payload = await res.json();
    if (Array.isArray(payload.initial_updates)) {
      payload.initial_updates.forEach(item => {
        const idx = INITIAL_UNIVS.findIndex(u => u.name === item.name);
        if (idx >= 0) {
          INITIAL_UNIVS[idx] = { ...INITIAL_UNIVS[idx], ...item };
        } else {
          INITIAL_UNIVS.unshift(item);
        }
      });
      renderInitialContent();
      renderInstantResults();
    }
    const syncEl = document.getElementById('remoteSyncTag');
    if (syncEl && payload.updated_at) {
      syncEl.textContent = `· 최신 반영: ${payload.updated_at}`;
    }
  } catch (e) {
    // Offline or local file mode: keep built-in data silently
  }
}

// Initialize
initVisitorStats();
renderHeroWatermark();
checkCutoffState();
setInterval(() => {
  checkCutoffState();
  renderInstantResults();
}, 1000);
renderTimetable();
renderInitialPills();
renderInitialContent();
renderTypePills();
renderRegionPills();
renderSuppContent();
loadRemoteUpdates();
setInterval(loadRemoteUpdates, 60000);
</script>'''

assert old_init_block in html, "old_init_block not found"
html = html.replace(old_init_block, new_init_block, 1)

with open("choohab.html", "w", encoding="utf-8") as f:
    f.write(html)

updates_json = {
  "updated_at": "2026-12-17 12:45",
  "note": "황부장의 2027학년도 수시 합격자 발표 실시간 연동 데이터 (choohab.html 자동 반영용)",
  "initial_updates": [
    {
      "cat": "new",
      "badge": "신규 공지 게시",
      "badgeCls": "badge-new",
      "region": "서울",
      "name": "고려대학교",
      "detail": "「2027학년도 수시모집 최초합격자 발표」 입학처 통합 공지사항 게시 (기존 예정일 12/18보다 조기 게시)",
      "url": "https://oku.korea.ac.kr"
    },
    {
      "cat": "new",
      "badge": "오늘 10:00 발표",
      "badgeCls": "badge-new",
      "region": "충북",
      "name": "한국교원대학교",
      "detail": "「2027학년도 수시모집 최초합격자 발표」 오늘(12/17) 10:00부터 조회 시작",
      "url": "https://www.knue.ac.kr"
    },
    {
      "cat": "new",
      "badge": "오늘 14:00 조회",
      "badgeCls": "badge-new",
      "region": "강원",
      "name": "상지대학교",
      "detail": "「2027학년도 수시모집 합격자 발표(한의예과·간호학과 포함)」 오늘(12/17) 14:00부터 조회 시작",
      "url": "https://www.sangji.ac.kr"
    },
    {
      "cat": "new",
      "badge": "오늘 16:00 조회",
      "badgeCls": "badge-new",
      "region": "강원",
      "name": "한림대학교",
      "detail": "「2027학년도 수시모집 최초합격자 발표 및 문서등록 안내」 공지 게시 (합격자 조회 오늘 16:00부터)",
      "url": "https://admission.hallym.ac.kr/admission/index.do"
    },
    {
      "cat": "today",
      "badge": "오늘 17:00 예정",
      "badgeCls": "badge-today",
      "region": "서울",
      "name": "이화여자대학교",
      "detail": "고교추천, 미래인재(서류형), 논술, 예체능서류 전형 오늘(12/17) 17:00 발표 예정",
      "url": "https://admission.ewha.ac.kr"
    }
  ]
}

with open("choohab-updates.json", "w", encoding="utf-8") as f:
    json.dump(updates_json, f, ensure_ascii=False, indent=2)

print("Generated choohab.html:", len(html), "bytes")
print("Generated choohab-updates.json")