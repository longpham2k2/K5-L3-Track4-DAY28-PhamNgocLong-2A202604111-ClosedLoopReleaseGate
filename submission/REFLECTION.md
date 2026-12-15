# Phản tư và khai báo sử dụng AI · Lab Day 28 (Buổi 13)

## 1. Khai báo sử dụng công cụ AI

- Công cụ đã dùng (ghi `Không sử dụng` nếu tự làm hoàn toàn): Antigravity (Gemini)
- Mục đích sử dụng: Giải thích khái niệm bài học (phát lại thời gian thực, open-loop shortcut, quy tắc 3/N, DAgger), hỗ trợ cài đặt các hàm kiểm định CP3–CP5, thiết kế bộ điều khiển `safe_policy_action` (thử thách mở), viết 2 kịch bản mở rộng ST1–ST2 (`stretch/`) và tổng hợp số liệu từ `results/` vào `submission/REPORT.md` và `submission/STRETCH.md`.

## 2. Kiểm chứng độc lập

- Nêu ít nhất một kết quả hoặc quy tắc cổng bạn đã tự kiểm chứng bằng số đo / kiểm thử đơn vị (nếu AI từng gợi ý sai, nêu rõ chỗ sai và cách phát hiện): Đã tự đối chiếu và kiểm chứng bằng `python run.py check CP1..CP5`, `python run.py all`, `python evaluate.py`, và kiểm tra trực tiếp `results/cp5_release_gate.json` & `results/release_sheet.json`: `v2_monolith` bị `ROLLBACK` (vì `reactive_grid_crash_rate = 1.0 > 0.4` và trượt `R2..R6`), `v2_dagger_only` bị `HOLD` (trượt `R2, R3, R4, R6`), còn `v2_staged_patch` đạt cả 6/6 quy tắc và được chọn `PROMOTE`. Ngoài ra:
  - Trong phần đối chiếu dự đoán 5, đã kiểm tra lại số đo thực tế trong `results/cp2_open_vs_closed.json` (`PercMLP_plus` có `ADE = 0.517528 m` < `PercMLP` `0.813165 m` dù vẫn cao hơn `EgoMLP` `0.033119 m`) thay vì suy diễn theo dự đoán ban đầu.
  - Ở thử thách mở `safe_policy_action`, lần chạy `evaluate.py` đầu tiên đạt `68.4/70.0` (bị trừ điểm do 18/13 lần `hard_brakes` trên P1/P2 vì ép `-2.4` ở nhánh khẩn cấp trên đường khô); sau khi kiểm chứng và giữ mức `-1.90` trên đường khô (chỉ xuống `-2.4` khi `road_wet` hoặc `gap_eff <= 0.35`), điểm `evaluate.py` tăng lên `68.68/70.0` với `0 %` va chạm trên P1, P2 và 46 kịch bản stress-test tự tạo.
  - Ở ST1 (`stretch/cluster_bootstrap.py`), phát hiện lỗi gọi sai tên tham số `perception_missed`/`extra_delay_s` khi chạy thử và đối chiếu lại chữ ký `lib.sim.run_episode` để sửa đúng thành `det_missed`/`det_detect_delay_s`, sau đó chạy xác nhận kết quả ST1 và ST2 (`results/st1_cluster_bootstrap.json`, `results/st2_cem_hunter.json`).
