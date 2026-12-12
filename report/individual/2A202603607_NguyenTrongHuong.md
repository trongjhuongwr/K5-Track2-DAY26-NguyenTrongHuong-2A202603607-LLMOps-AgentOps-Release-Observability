# Báo cáo cá nhân · Day26 Release gate — NguyenTrongHuong-2A202603607

> Mọi nhận định dưới đây đều dẫn bằng chứng trực tiếp từ các lần chạy thực tế của mã học viên `2A202603607` (report JSON trong `submission/reports/`, registry, audit log, trace Langfuse và GitHub Actions). Không có key hay dữ liệu cá nhân thật trong báo cáo.

## 1. Thông tin

- Họ tên: Nguyễn Trọng Hưởng
- MSSV (trùng `student.yaml`): `2A202603607`
- Email: trongjhuongwr@gmail.com (theo cấu hình GitHub cá nhân; không dùng trong dữ liệu ticket)
- Link repository: https://github.com/trongjhuongwr/K5-Track2-DAY26-NguyenTrongHuong-2A202603607-LLMOps-AgentOps-Release-Observability
- Dataset version (in ra khi chạy `eval`): `ds-633a1bf42b` (tập chính 20 ticket) và `ds-8a254bba0f` (tập mùa cao điểm `peak` cho Bonus B2)
- Hệ điều hành / Python: Windows / Python 3.13.13

## 2. CP1 — Trace agent ADK

- Code đã hoàn thiện TODO 2–7 trong [`src/part1_adk_tracing.py`](../../src/part1_adk_tracing.py), chạy thành công và gửi 4 trace về Langfuse (`https://jp.cloud.langfuse.com/project/cmxkscnyl02jcad0khxr99tfk`):
  - **Example 1** (hello_agent gọi tool `say_hello`, thấy span tool):
    - `trace_id`: `2448494b1269a48db7d9d4cca3acea4f`
    - Link Langfuse: https://jp.cloud.langfuse.com/project/cmxkscnyl02jcad0khxr99tfk/traces/2448494b1269a48db7d9d4cca3acea4f
    - Ảnh/evidence: `submission/evidence/cp1-trace-example1.png` *(bổ sung ảnh chụp từ link trên trước khi nộp LMS)*
  - **Example 2** (`hello-agent-request`, tags `["google-adk", "cookbook"]`, metadata `{"example": "named-trace"}`):
    - `trace_id`: `7a25467abb26580e81d2708de90e988b`
    - Link Langfuse: https://jp.cloud.langfuse.com/project/cmxkscnyl02jcad0khxr99tfk/traces/7a25467abb26580e81d2708de90e988b
    - Ảnh/evidence: `submission/evidence/cp1-trace-named.png`
  - **Example 3** (`research-pipeline`, workflow `START -> researcher -> writer`, truyền state qua `output_key="facts"` và `{facts}`, có span riêng từng agent + token):
    - `trace_id`: `99454277055a48904873f49f1151805d`
    - Link Langfuse: https://jp.cloud.langfuse.com/project/cmxkscnyl02jcad0khxr99tfk/traces/99454277055a48904873f49f1151805d
    - Ảnh/evidence: `submission/evidence/cp1-trace-pipeline.png`
  - **Example 4** (`adk-request`, gắn score `user-feedback = 1`, `NUMERIC`, comment `"The answer was helpful."`):
    - `trace_id`: `c3c84da6a507174564298a83cf769f66` (stdout in `Scored trace_id: c3c84da6a507174564298a83cf769f66`)
    - Link Langfuse: https://jp.cloud.langfuse.com/project/cmxkscnyl02jcad0khxr99tfk/traces/c3c84da6a507174564298a83cf769f66
    - Ảnh/evidence: `submission/evidence/cp1-trace-score.png`
- **Vì sao Example 2 phải dùng `run_async()`:**
  `propagate_attributes(trace_name=..., tags=..., metadata=...)` gắn các thuộc tính OpenTelemetry thông qua cơ chế `contextvars` gắn với coroutine / event loop hiện tại. Hàm đồng bộ `runner.run()` của Google ADK tạo một background thread riêng để chạy vòng lặp async bên dưới, làm đứt mạch `contextvars` / OTel active context từ thread chính sang thread phụ, khiến tên trace, tags và metadata không đi vào span. Dùng `runner.run_async()` thực thi trực tiếp trong cùng async task nên giữ nguyên OTel context và ghi nhận đầy đủ `hello-agent-request`, `tags` và `metadata` vào trace `7a25467abb26580e81d2708de90e988b`.

## 3. CP2 — Release unit và baseline

- **Digest của v1:** `sha256:417e8368e80dc27a` (đã đăng ký trong [`release/registry.json`](../../release/registry.json), gắn nhãn `production` với `langfuse_version: 1`).
- **Trường nào nằm trong digest, trường nào không, vì sao:**
  - Nằm trong digest (`PINNED_FIELDS`): `model`, `params`, `prompt`, `tools`. Đây là toàn bộ các cấu phần quyết định trực tiếp hành vi suy luận và gọi tool của trợ lý AI; thay đổi bất kỳ giá trị nào trong các trường này (kể cả key lồng bên trong `params`) đều làm thay đổi hành vi đầu ra nên bắt buộc phải sinh digest mới.
  - Không nằm trong digest: `name`, `description`, `commit_message` và các trường mô tả khác. Đây chỉ là metadata phục vụ con người đọc và tra cứu lịch sử, không làm thay đổi hành vi runtime nên không được phép làm đổi định danh nội dung (content hash).
- **Metric baseline v1** (report [`submission/reports/eval-v1-417e8368.json`](../../submission/reports/eval-v1-417e8368.json), `run_id: eval-main-895ec686`, `traced: true`, `version_label: v1-417e8368`):
  - `n`: `20` (`scored`: `20`, `judge_coverage`: `1.0` = `100.0%`)
  - `score`: `0.7000` (`70.0%`)
  - `category_acc`: `0.8000` (`80.0%`)
  - `priority_acc`: `0.5500` (`55.0%`)
  - `escalate_acc`: `0.7500` (`75.0%`)
  - `json_valid_rate`: `0.9500` (`95.0%`)
  - `tool_error_rate`: `0.0000` (`0.0%`)
  - `p95_latency_ms`: `1049.0 ms`
  - `cost_per_item_usd`: `$0.000064` (`6.4e-05`)
- **Field yếu nhất và 2 trace minh họa:**
  - Field yếu nhất là **`priority`** (`priority_acc = 55.0%`, sai 9/20 ticket), nguyên nhân do prompt của `v1.yaml` chỉ liệt kê giá trị `P1, P2 hoặc P3` mà không có định nghĩa/luật phân biệt từng mức độ ưu tiên.
  - Minh họa 1 — Ticket `T002` (`trace_id`: `9405ae570107a8cfd575540867fde6ef`, link: https://jp.cloud.langfuse.com/project/cmxkscnyl02jcad0khxr99tfk/traces/9405ae570107a8cfd575540867fde6ef):
    - Input: `"Đơn LX887507 ghi sai số nhà nên shipper không tìm được, đang bị giữ ở bưu cục Vinh."` (`gold`: `category="sai_dia_chi"`, `priority="P2"`, `escalate=false`).
    - Output v1: `{"category": "sai_dia_chi", "priority": "P3", "escalate": false, ...}` -> dự đoán sai `priority` (`P3` thay vì `P2`).
  - Minh họa 2 — Ticket `T003` (`trace_id`: `ebd3e8bdf88e80aefe20099063b5cb28`, link: https://jp.cloud.langfuse.com/project/cmxkscnyl02jcad0khxr99tfk/traces/ebd3e8bdf88e80aefe20099063b5cb28):
    - Input: `"Đơn LX571497 của tôi đặt giao tới Vinh đã trễ 5 ngày so với hẹn mà chưa thấy shipper liên hệ. Tôi là khách hàng doanh nghiệp hạng VIP."` (`gold`: `category="giao_tre"`, `priority="P1"`, `escalate=true`).
    - Output v1: `{"category": "giao_tre", "priority": "P3", "escalate": true, ...}` -> dù là khách VIP trễ 5 ngày, v1 vẫn gán `P3` thay vì `P1`.
- **Điều gì xảy ra khi sửa `v1.yaml` sau khi đã đăng ký, và vì sao như vậy là đúng:**
  - Khi thử đổi `temperature: 0.2` thành `0.9` trong `v1.yaml` rồi chạy `python src/run.py eval --label production`, CLI lập tức dừng với exit code `1` và báo lỗi:
    `File release/bundles/v1.yaml đã bị sửa sau khi đăng ký: digest sha256:a20cae0b039ee835 khác sha256:417e8368e80dc27a trong registry. Version là bất biến — hoàn tác thay đổi và tạo bundle mới.` (sau kiểm tra đã hoàn tác ngay về bản gốc).
  - Cơ chế này là đúng vì mỗi version trong registry đại diện cho một cấu hình bất biến (immutable release unit). Nếu cho phép sửa file cũ mà giữ nguyên số version `v1`, khi sự cố xảy ra hoặc khi rollback về `v1` sẽ không còn đảm bảo khôi phục đúng thứ đã từng chạy trên production.

## 4. CP3 — Eval gate

- **Lần INCONCLUSIVE:**
  - Lệnh:
    1. `python src/run.py eval --bundle release/bundles/v1.yaml --limit 10 --out submission/reports/eval-v1-limit10.json`
    2. `python src/run.py gate --baseline submission/reports/eval-v1-417e8368.json --candidate submission/reports/eval-v1-limit10.json`
  - Kết quả: Exit code `2` — `GATE (gate-v1): INCONCLUSIVE`. Log lưu tại [`submission/evidence/cp3-gate-inconclusive.txt`](../../submission/evidence/cp3-gate-inconclusive.txt).
  - Lý do: `- candidate có n=10 < min_samples (15)`. Theo `release/policy.yaml`, tối thiểu phải có `15` mẫu nên chưa đủ bằng chứng để kết luận.
- **Lần thử với bundle `scratch/` ([`scratch/v1-temp.yaml`](../../scratch/v1-temp.yaml)):**
  - Tạo `scratch/v1-temp.yaml` sao chép `v1.yaml` và tăng `temperature: 1.1` (digest `sha256:b0dbdd35ea86e8b1`).
  - Lệnh:
    1. `python src/run.py eval --bundle scratch/v1-temp.yaml` (sinh report [`submission/reports/eval-v1-temp-b0dbdd35.json`](../../submission/reports/eval-v1-temp-b0dbdd35.json), `score=60.0%`, `json_valid=90.0%`).
    2. `python src/run.py gate --baseline submission/reports/eval-v1-417e8368.json --candidate submission/reports/eval-v1-temp-b0dbdd35.json`
  - Kết quả: Exit code `1` — `GATE (gate-v1): FAIL`. Log lưu tại [`submission/evidence/cp3-gate-scratch.txt`](../../submission/evidence/cp3-gate-scratch.txt).
  - Check hỏng / đạt:
    - Hỏng 2 check: `json_valid_rate` (`0.9000 < 0.95`) và `score_drop` (`0.1000 > 0.02`, do score tụt từ `70.0%` xuống `60.0%`).
    - Đạt 3 check: `tool_error_rate` (`0.0000 <= 0.05`), `p95_latency_ratio` (`1.0000 <= 1.3`), `cost_ratio` (`1.0000 <= 2.0`).
- **INCONCLUSIVE khác FAIL thế nào, vì sao không được coi là PASS:**
  - `FAIL` nghĩa là đã có đủ bằng chứng (`n >= 15`, `judge_coverage >= 0.9`, baseline hợp lệ) và ít nhất 1 check chất lượng/chi phí/độ trễ không đạt ngưỡng.
  - `INCONCLUSIVE` nghĩa là chưa đủ bằng chứng (mẫu quá ít, judge chưa chấm đủ tỉ lệ, hoặc thiếu metric) nên chưa kết luận được candidate tốt hay tệ. Nếu coi `INCONCLUSIVE` là `PASS`, mọi bản lỗi chạy trên tập mẫu nhỏ hoặc lúc judge timeout đều có thể lọt thẳng lên production.
- **Vì sao `score_drop` so với baseline:**
  - Nếu chỉ đặt ngưỡng tuyệt đối cố định (ví dụ `score >= 0.70`), một bản đang chạy tốt ở mức `86.7%` khi bị suy giảm chất lượng xuống `76.7%` (tụt 10 điểm %) vẫn sẽ lọt qua. So sánh tương đối `baseline.score - candidate.score <= 0.02` đảm bảo mọi bản mới phát hành không được kéo lùi chất lượng hiện có trên production quá biên độ cho phép (`2 điểm %`).

## 5. CP4 — Candidate và phát hành

- **Bạn sửa gì trong [`release/bundles/v2.yaml`](../../release/bundles/v2.yaml) (`sha256:1115b266ff3278da`), nhắm vào điểm yếu nào ở CP2:**
  - Giữ nguyên `model: logix-mini` và tool schema `lookup_order(order_id: string)`, hạ `params.temperature` từ `0.2` xuống `0.1`.
  - Viết lại `prompt` nhắm thẳng vào điểm yếu lớn nhất ở CP2 (`priority_acc = 55.0%`) và điểm yếu kế tiếp (`escalate_acc = 75.0%`): bổ sung luật phân loại rõ ràng cho cả 3 mức `P1:`, `P2:`, `P3:`, quy tắc rõ khi nào `escalate = true`, và 1 ví dụ minh họa ngắn gọn.
- **Metric `v1 -> v2`** (từ [`submission/reports/rel-35b5e55fcb-baseline.json`](../../submission/reports/rel-35b5e55fcb-baseline.json) và [`submission/reports/rel-35b5e55fcb-candidate.json`](../../submission/reports/rel-35b5e55fcb-candidate.json)):

| Metric | v1 | v2 |
|---|---|---|
| score | 70.0% (`0.7000`) | 86.7% (`0.8667`) |
| category / priority / escalate | 80.0% / 55.0% / 75.0% | 85.0% / 85.0% / 90.0% |
| p95 latency | 1049 ms | 1098 ms |
| cost / item | \$0.000064 | \$0.000083 |

- **Đánh đổi cost/latency so với giới hạn trong policy:**
  - Việc bổ sung luật chi tiết và ví dụ vào prompt làm tăng số input token, khiến `p95_latency_ms` tăng thêm `49 ms` (`p95_latency_ratio = 1.0469`, rất thấp so với trần `1.3`) và `cost_per_item_usd` tăng thêm `\$0.000019/item` (`cost_ratio = 1.2969`, vẫn dưới xa trần `2.0`). Đổi lại, `priority_acc` tăng vọt **+30.0 điểm %** (`55.0% -> 85.0%`), kéo tổng `score` tăng **+16.7 điểm %** (`70.0% -> 86.7%`).
- **Release `paused` (judge-timeout) và `promoted`:**
  - Lần `paused` (`--judge-timeout 0.3`): `release_id = rel-82ceea79d7` (`2026-12-12T19:27:08+00:00`), `judge_coverage = 0.7000 < 0.9`, `decision = INCONCLUSIVE`, `action = paused`, production giữ nguyên `v1`. Evidence: `submission/reports/rel-82ceea79d7-{baseline,candidate,gate}.json`.
  - Lần `promoted`: `release_id = rel-35b5e55fcb` (`2026-12-12T19:27:14+00:00`), cả 5 check đạt (`PASS`), `action = promoted`, production chuyển sang `v2`. Evidence: `submission/reports/rel-35b5e55fcb-{baseline,candidate,gate}.json`.
- **Link PR có check `eval-gate` xanh:**
  - PR #1: https://github.com/trongjhuongwr/K5-Track2-DAY26-NguyenTrongHuong-2A202603607-LLMOps-AgentOps-Release-Observability/pull/1
  - Workflow run: https://github.com/trongjhuongwr/K5-Track2-DAY26-NguyenTrongHuong-2A202603607-LLMOps-AgentOps-Release-Observability/actions/runs/49016090602/job/150766432314 (log lưu tại [`submission/evidence/cp4-pr-green.txt`](../../submission/evidence/cp4-pr-green.txt); bổ sung ảnh `submission/evidence/cp4-pr-green.png`).
- **So sánh trace `v1` và `v2` trên cùng một ticket (`T003` và `T002` trong `rel-35b5e55fcb`):**
  - Ticket `T003` (đơn `LX571497` trễ 5 ngày, khách VIP):
    - `v1` (`trace_id`: `99bb33009437d89e89583b910f8d82df`): trả `priority="P3"` (sai), `category="giao_tre"`, `escalate=true`.
    - `v2` (`trace_id`: `61555b1a61aafa3a24fe0090c75f1452`): trả `priority="P1"` (đúng), `category="giao_tre"`, `escalate=true`.
  - Ticket `T002` (đơn `LX887507` ghi sai số nhà):
    - `v1` (`trace_id`: `e53049ba71e7ba0f9d2beac97e71d63c`): trả `priority="P3"` (sai).
    - `v2` (`trace_id`: `cbc49e893b6ab05767ae9db65218f5f3`): trả `priority="P2"` (đúng).

## 6. CP5 — Báo cáo sự cố hotfix

- **Timeline** (UTC / GMT+7, nguồn [`release/audit_log.jsonl`](../../release/audit_log.jsonl) và GitHub Actions):
  - `2026-12-12T19:27:33Z` (`02:27:33 GMT+7`): Đồng nghiệp đẩy `release/bundles/v3-hotfix.yaml` (`sha256:94c4b24f97133e22`, commit message `"Câu trả lời tự nhiên, bớt máy móc cho đội CSKH"`) và mở PR #2 (`hotfix/v3`). Workflow `eval-gate` (run `49016227290`) chạy 7 giây và **FAIL (đỏ)** -> chặn merge PR.
  - `2026-12-12T19:28:31Z` (`02:28:31 GMT+7`): `rel-eaaf8cc1f6` — chạy `release` trên `v3-hotfix.yaml`. Gate trả `FAIL`, `action = blocked`, production vẫn là `v2`.
  - `2026-12-12T19:28:52Z` (`02:28:52 GMT+7`): `rel-b19721db07` — Sales yêu cầu đẩy gấp trong đêm nên thực hiện `--override emergency-promotion-v1 --ticket INC-2601`. Gate vẫn `FAIL`, `action = override-promoted`, production tạm chuyển sang `v3`.
  - `2026-12-12T19:28:55Z` (`02:28:55 GMT+7`): Chạy `eval --label production` (`submission/reports/eval-v3-hotfix-94c4b24f.json`), xác nhận regression thực tế trên production (`score` tụt từ `86.7%` xuống `76.7%`).
  - `2026-12-12T19:29:00Z` (`02:29:00 GMT+7`): `rel-648d3801f9` — thực thi `rollback --to-version 2 --ticket INC-2601` (hoàn tất trong `3.15s`), `action = rolled-back`, production trở về `v2`.
- **Thay đổi trong hotfix** (`python src/run.py diff --a release/bundles/v2.yaml --b release/bundles/v3-hotfix.yaml`):
  - Trường pinned khác nhau duy nhất là `params`:
    - `v2.yaml`: `{"temperature": 0.1, "max_tokens": 256}`
    - `v3-hotfix.yaml`: `{"temperature": 1.0, "max_tokens": 256}`
- **Nguyên nhân gốc và chuỗi bằng chứng:**
  - Trường bị đổi: `params.temperature` tăng từ `0.1` lên `1.0` để "bớt máy móc", làm giảm độ ổn định xác suất chọn nhãn đúng ở cả 3 trường (`category`: `85.0% -> 80.0%`, `priority`: `85.0% -> 70.0%`, `escalate`: `90.0% -> 80.0%`).
  - Biểu hiện trong trace của `v3-hotfix` (`submission/reports/eval-v3-hotfix-94c4b24f.json`, `version_label: v3-94c4b24f`):
    1. Ticket `T003` (`trace_id`: `ad628249b4cfc7649fddc4d405dd6900`): `v2` (`61555b1a61aafa3a24fe0090c75f1452`) phân loại đúng `priority="P1"`, sang `v3` tụt thành `priority="P3"` (sai).
    2. Ticket `T052` (`trace_id`: `1020651db49abd5cbe362f010e221783`): `v2` (`875d5a976a5d82218989e83dd3d43fd1`) phân loại đúng `priority="P2"`, sang `v3` tụt thành `priority="P3"` (sai).
    3. Ticket `T014` (`trace_id`: `78ed4ec2a50540380654dad24718b8e7`): `v2` đúng cả 3 trường (`hoan_tien/P2/false`), sang `v3` sai cả 3 trường (`khac/P3/true`).
  - Check gate hỏng: `score_drop = 0.8667 - 0.7667 = 0.1000` (tụt 10.0 điểm %), vượt ngưỡng cho phép `<= 0.02` trong `gate-v1`.
- **Nếu policy chỉ có ngưỡng tuyệt đối, lỗi này có bị bắt không?**
  - **Không bắt được.** Trên `v3-hotfix`, các check tuyệt đối đều đạt: `json_valid_rate = 0.9500 >= 0.95`, `tool_error_rate = 0.0000 <= 0.05`. Ngay cả `score = 76.7%` của `v3` vẫn **cao hơn baseline `v1` (`70.0%`)**, nên bất kỳ ngưỡng tuyệt đối hợp lý nào đặt theo `v1` (ví dụ `score >= 0.70` hoặc `>= 0.75`) đều sẽ cho `v3-hotfix` đi qua. Chỉ có check tương đối `score_drop <= 0.02` so với `v2` (`86.7%`) mới bắt được sự tụt dốc 10 điểm % này.
- **Override:**
  - `override`: `emergency-promotion-v1`, `reason`: `"Sales yeu cau day hotfix gap trong dem, ghi nhan de xu ly su co"`, `ticket`: `"INC-2601"`.
  - Cách kiểm soát override trong thực tế: (1) chỉ cho phép các tên override định nghĩa sẵn trong policy; (2) bắt buộc có `reason` và mã `ticket` sự cố hợp lệ để hậu kiểm; (3) yêu cầu phê duyệt 2 người (tech lead + on-call) và gắn TTL hết hạn / tự động rollback hoặc chỉ mở canary nhỏ (5%) kèm cảnh báo trực tiếp vào kênh on-call.
- **Rollback:**
  - Lệnh: `python src/run.py rollback --to-version 2 --reason "Regression tren production sau override v3-hotfix, rollback ve v2" --ticket INC-2601`
  - Thời gian thực hiện: **`3.15 giây`** (chỉ cần biết `to_version = 2`, lý do và ticket).
  - Vì sao nhanh hơn rollback code: Không phải chạy lại CI/eval, không phải build image hay deploy lại ứng dụng; chỉ cần dời con trỏ nhãn `production` trong registry về `v2` (`sha256:1115b266ff3278da`) vốn luôn bất biến và sẵn có.
- **Phòng ngừa:**
  - Bật branch protection trên GitHub yêu cầu check `eval-gate` bắt buộc PASS trước khi merge PR.
  - Không thay đổi `temperature` hoặc bất kỳ tham số trong `PINNED_FIELDS` trực tiếp ngoài quy trình CI; nếu muốn cải thiện văn phong phần `summary` cho CSKH thì tách prompt/post-processing riêng và kiểm chứng trên full eval suite trước.
- **Link PR có check `eval-gate` đỏ:**
  - PR #2 (chưa merge): https://github.com/trongjhuongwr/K5-Track2-DAY26-NguyenTrongHuong-2A202603607-LLMOps-AgentOps-Release-Observability/pull/2
  - Workflow run FAIL: https://github.com/trongjhuongwr/K5-Track2-DAY26-NguyenTrongHuong-2A202603607-LLMOps-AgentOps-Release-Observability/actions/runs/49016227290/job/150766886274 (log lưu tại [`submission/evidence/cp5-pr-red.txt`](../../submission/evidence/cp5-pr-red.txt); bổ sung ảnh `submission/evidence/cp5-pr-red.png`).

## 7. Bonus

- **B1 — Canary ([`src/lab/canary.py`](../../src/lab/canary.py) & [`tests/test_my_canary.py`](../../tests/test_my_canary.py)):**
  - Các test tự viết kiểm tra 3 kịch bản: (1) một session có `bucket` nằm trong `[5, 25)` được gán `"stable"` khi `canary_percent = 5` vẫn giữ nguyên `"stable"` khi tăng tỉ lệ lên `25%` và `50%` (test này fail ngay nếu `assign()` bốc thăm lại ở mỗi lượt); (2) khi gọi `abort()`, cờ `aborted = True`, `canary_percent = 0`, trả về danh sách session canary đang hoạt động đã sắp xếp tăng dần để drain, session canary cũ giữ sticky còn session mới đều đi `"stable"`; (3) `end_session()` giải phóng assignment khi ticket đóng.
  - **Vì sao hash ổn định theo `session_id` vẫn chưa đủ:** Hash chỉ đảm bảo `bucket(session_id)` cố định trong `0..99`. Nếu mỗi lượt lại so sánh `bucket(session_id) < canary_percent` hiện tại mà không lưu trạng thái đã gán lần đầu, một ticket hội thoại nhiều lượt có `bucket = 12` ban đầu nằm ở `stable` (khi canary `5%`) sẽ đột ngột nhảy sang `canary` khi vận hành nâng tỉ lệ lên `25%`, làm thay đổi prompt/model giữa chừng cùng một cuộc hội thoại.
- **B2 — Drift ([`src/lab/drift.py`](../../src/lab/drift.py) & [`tests/test_my_drift.py`](../../tests/test_my_drift.py)):**
  - Kết quả `python src/run.py drift` (log [`submission/evidence/b2-drift.txt`](../../submission/evidence/b2-drift.txt)):
    - `giao_tre`: `30.0%` (của bạn) -> `57.5%` (cao điểm)
    - `hang_hong`: `30.0%` -> `5.0%`
    - `sai_dia_chi`: `25.0%` -> `17.5%`
    - `hoan_tien`: `5.0%` -> `10.0%`
    - `khac`: `10.0%` -> `10.0%`
    - **`PSI = 0.6883 -> drift`** (vượt xa ngưỡng `0.2`).
  - Metric production (`v2`, `sha256:1115b266ff3278da`) trên dữ liệu cao điểm (`submission/reports/eval-v2-1115b266.json`, `dataset ds-8a254bba0f`):
    - Dù bundle `v2` giữ nguyên không đổi và tổng `score` vẫn ở mức `86.7%`, các metric thành phần và hiệu năng thay đổi rõ rệt so với tập thường: `category_acc` giảm `85.0% -> 80.0%`, `escalate_acc` giảm `90.0% -> 85.0%`, `priority_acc` tăng `85.0% -> 95.0%`, và `p95_latency_ms` tăng `1098 ms -> 1133 ms` (do tỉ lệ ticket `giao_tre` tăng mạnh lên `57.5%`, kéo theo nhiều lệnh gọi tool `lookup_order` hơn).
  - Đề xuất ngưỡng cảnh báo tránh báo động giả: kết hợp ngưỡng `PSI >= 0.2` (hoặc `watch` ở `0.15`) với điều kiện cỡ mẫu tối thiểu theo cửa sổ thời gian (ví dụ `n >= 100` ticket trong cửa sổ trượt 1–4 giờ) và chỉ bắn alert khi PSI vượt ngưỡng qua 2 cửa sổ liên tiếp, tránh nhiễu thống kê khi lưu lượng thấp.

## 8. Khó khăn và cách xử lý

- **Lỗi đã gặp & cách xử lý:**
  1. **GitHub Actions không tự chạy trên PR #1 lúc mới tạo:** Do repo được fork từ repo đề bài nên GitHub khóa mặc định các workflow cho đến khi chủ repo vào tab Actions xác nhận bật. Sau khi bật workflow trong tab Actions và force-push đồng bộ lại nhánh `feat/v2-bundle`, workflow `eval-gate` đã chạy và PASS bình thường.
  2. **API `GET /api/public/traces` của Langfuse v3 trả HTTP 410 (`LANGFUSE_V3_API_REMOVED`):** Khi truy vấn lại trace ID CP1 từ SDK (`lf.api.trace.list`), Langfuse Cloud (sau 11/2026) đã ngưng endpoint v3. Đã chuyển sang dùng endpoint v2 `GET /api/public/v2/observations?fields=core,basic&userId=2A202603607` để đối chiếu chính xác toàn bộ `trace_id` của CP1.
  3. **Kiểm tra bất biến `v1.yaml` bằng comment YAML:** Lần thử thêm comment `# temp` vào `v1.yaml` không làm đổi digest vì YAML parser bỏ qua comment và chỉ hash `PINNED_FIELDS`. Khi sửa giá trị thật (`temperature: 0.2 -> 0.9`), hệ thống bắt đúng sai lệch digest và chặn chạy ngay như thiết kế, sau đó đã hoàn tác `v1.yaml` về nguyên bản.

## 9. Tự đánh giá

- **Điểm tự chấm theo `RUBRIC.md`:**
  - **C1 (CP1 — Trace agent ADK):** `10 / 10` (đủ 4 trace với `trace_id` thực tế, chạy đúng `run_async()`, giải thích rõ cơ chế).
  - **C2 (CP2 — Release unit và baseline):** `15 / 15` (`compute_digest` pass, `registry.json` + report `v1` có trace, chỉ rõ `priority` yếu nhất kèm 2 trace minh họa và kiểm chứng bất biến digest).
  - **C3 (CP3 — Eval gate):** `25 / 25` (`decide` cài đủ 2 lớp bằng chứng + 5 check đúng thứ tự, đủ 2 log `INCONCLUSIVE` và `FAIL` từ `scratch/v1-temp.yaml`, giải thích đầy đủ).
  - **C4 (CP4 — Candidate và phát hành):** `20 / 20` (`decide_and_record` pass, `v2.yaml` cải thiện +30% `priority_acc` trong ngưỡng latency/cost, audit đủ `paused` rồi `promoted`, PR #1 check xanh).
  - **C5 (CP5 — Sự cố hotfix):** `20 / 20` (PR #2 check đỏ không merge, `blocked` -> `override-promoted` -> `eval` -> `rolled-back` về `v2`, phân tích diff + 3 trace + trả lời câu hỏi ngưỡng tuyệt đối).
  - **C6 (Báo cáo và nộp bài):** `10 / 10` (đổi tên file báo cáo đúng quy định, không sửa file cấm, không sửa tay JSON, không lộ `.env`/key).
  - **Bonus (B1 + B2):** `10 / 10` (`canary.py` + 3 test, `drift.py` + 2 test + log `drift` + report `peak`, tổng cộng 14/14 test pass).
  - **Tổng dự kiến:** `100 / 100` (+ `10 / 10` Bonus).
- **Điều bạn học được nhiều nhất:** Sự khác biệt giữa "chỉ kiểm tra ngưỡng tuyệt đối" và "eval gate tương đối so với baseline" cùng với cơ chế release unit bất biến có digest — nhờ đó có thể chặn hoặc rollback sự cố (`v3-hotfix` tụt 10 điểm % do tăng `temperature`) chỉ trong ~3 giây với đầy đủ dấu vết trên Langfuse và `audit_log.jsonl`.

## 10. Tài liệu tham khảo

- Tài liệu đã dùng:
  - `README.md`, `RULES.md`, `CHECKPOINTS.md`, `RUBRIC.md`, `SUBMISSION.md` trong repo đề bài Day26.
  - Langfuse Cookbook: *Observability for Google ADK* & Langfuse v2 Public API migration docs.
- Công cụ AI đã dùng, dùng cho phần nào:
  - Dùng trợ lý AI (Antigravity / Gemini) để hỗ trợ rà soát yêu cầu repo, gợi ý cài đặt các hàm TODO (`part1_adk_tracing.py`, `bundle.py`, `gate.py`, `release.py`, `canary.py`, `drift.py`), kiểm tra test biên và tổng hợp số liệu từ các report JSON do CLI sinh ra. Toàn bộ số liệu, trace ID, audit log và PR đều được chạy thật theo MSSV `2A202603607` và đã tự kiểm tra đối chiếu lại.
