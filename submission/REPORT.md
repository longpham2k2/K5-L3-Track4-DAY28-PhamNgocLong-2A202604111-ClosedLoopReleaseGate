# Báo cáo & Phiếu phát hành v2 · Lab Day 28 (Buổi 13)

- **MSHV:** 2A202604111
- **Họ và tên:** Phạm Ngọc Long
- **Lớp (L3/L4):** L3

## 1. Dự đoán

Điền 5 dự đoán **trước khi** chạy `python run.py all` (kiểm tra bằng `python run.py check CP0`):

| # | Câu hỏi | Dự đoán |
|---|---|---|
| 1 | Bộ nhận thức `det-v2` có độ trễ trung bình ~27 ms (nhỏ hơn ngân sách 33,3 ms ở 30 Hz). Khi phát lại theo thời gian thực trên cảnh đông người, tỷ lệ rớt khung có bằng 0 % không? | Không, vì 27 ms chỉ là độ trễ trung bình; ở cảnh đông người vẫn có những khung vượt quá 33,3 ms bị che khuất bởi trung bình và bởi cách chạy liên tiếp không kiểm tra hạn chót 33,3 ms của từng khung |
| 2 | Planner `EgoMLP` chỉ đọc lịch sử tốc độ 1,5 s qua của chính robot (không nhìn vật cản) sẽ xếp hạng cao hay thấp trên sai số L2 vòng hở? Và chuyện gì xảy ra khi cho tự cầm lái vòng kín? | Planner chỉ học trạng thái ego thì chắc chắn sẽ xếp hạng cao (sai số L2 thấp) cho kiểm tra vòng hở vì vòng hở chỉ đo độ khớp quỹ đạo so với nhật ký đã ghi. Khi được cầm lái trong vòng kín (closed-loop) thì khả năng rất cao sẽ xảy ra va chạm và đạt điểm cực thấp. |
| 3 | Nếu giữ nguyên chuyển động đã ghi của xe bám đuôi trong log (phát lại không phản ứng), planner an toàn phanh sớm trước người đi bộ sẽ gặp hiện tượng gì? | Xe bám đuôi không phản ứng (chạy theo quỹ đạo cũ trong log lúc người lái chưa phanh sớm) sẽ không giảm tốc kịp khi planner an toàn phanh sớm trước người đi bộ, dẫn đến va chạm đuôi giả (false rear-end collision) và làm bài kiểm tra phát lại cứng đánh giá sai / loại nhầm cả planner an toàn. |
| 4 | Chạy thử 30 lượt đêm mưa không xảy ra va chạm nào (`0/30`): có đủ bằng chứng kết luận xác suất va chạm dưới 1 % ở mức tin cậy 95 % không? | Không, ngay cả với 0/30 lượt bị va chạm ở mức tin cậy 95%, theo quy tắc 3/N, cận trên xác suất va chạm vẫn lên tới ~9.5-10% (rất xa so với ngưỡng <1%). Cần ít nhất khoảng 300 lượt không lỗi mới có thể coi là đủ bằng chứng |
| 5 | Khi huấn luyện bù dữ liệu vòng kín bằng thuật toán DAgger (`PercMLP_plus`), sai số L2 vòng hở so với nhật ký người lái sẽ giảm (tốt hơn) hay tăng (kém hơn) so với `PercMLP`? | PercMLP mới chỉ học theo log của người lái giỏi, nên L2 đang tối ưu, tuy nhiên gặp ca lạ trong vòng kín thì lúng túng, đánh giá không được tốt. Nếu huấn luyện cải thiện với thuật toán DAgger, sai số L2 khả năng cao sẽ tăng (không còn khớp với hành vi của người lái giỏi) nhưng bù lại đánh giá trong vòng kín sẽ tốt hơn. |

## 2. Phát lại nhật ký và kiểm toán lát cắt (CP1 · Chặng 1 của Phiếu phát hành)

- Trường còn thiếu trong thẻ kê khai lỗi (`incomplete_manifest`): _(điền)_ — hậu quả nếu thiếu trường này: _(điền)_
- Độ trễ trung bình của `det-v2` = _(điền)_ ms, nhưng tỷ lệ rớt khung thời gian thực `v2_frame_drop_rate` = _(điền)_.
- Lát cắt bị suy giảm trên `det-v2`: _(điền)_ (mức thay đổi Recall = _(điền)_).

## 3. Vòng hở so với Vòng kín (CP2 · Chặng 2)

- Hạng 1 vòng hở (L2 thấp nhất): _(điền)_ (`ADE` = _(điền)_ m) · Hạng 1 vòng kín: _(điền)_ (`score` = _(điền)_).
- Hệ số tương quan hạng Spearman `spearman_goodness_corr` = _(điền)_. Giải thích cơ chế shortcut của `EgoMLP` và lệch phân phối trạng thái (*covariate shift*) của `PercMLP` (đối chiếu `results/fig_cp2_open_vs_closed.png`): _(điền)_

## 4. Kịch bản và Tác nhân phản ứng (CP3 · Chặng 4–5)

- Số va chạm đuôi giả được loại bỏ khi chuyển từ `replay` sang `reactive`: _(điền)_ lượt.
- Độ bao phủ miền vận hành của 90 đoạn log tự nhiên: _(điền)_ / 20 ô (`coverage_ratio` = _(điền)_).
- Tỷ lệ ô va chạm trên lưới cắt ngang 30 biến thể: `PercMLP` = _(điền)_ so với `PercMLP_plus` = _(điền)_ (`results/fig_cp3_cutin_grid.png`).

## 5. Thống kê Wilson, Oracle Substitution và Cổng phát hành (CP4–CP5 · Chặng 3, 6 và 7)

- Khoảng tin cậy Wilson 95 % trên 60 kịch bản ghép cặp: `v1` = _(điền)_, `v2_monolith` = _(điền)_, `v2_staged_patch` = _(điền)_; khoảng **Scene-Cluster Bootstrap 95 %** của `v2_staged_patch` = _(điền)_; số cặp bất đồng (`discordant_pairs`) = _(điền)_.
- Cận trên xác suất va chạm khi 0/30 lượt lỗi (`rule_of_three_upper_bound`) = _(điền)_.
- Kết quả **Oracle Substitution** trên dữ liệu MSHV của bạn: nút thắt số 1 là khối _(điền)_ (mức tăng thành công +_(điền)_).
- Tham số **lá chắn an toàn (`tune_safety_shield`)** bọc `PercMLP`: `shield_ttc_s` = _(điền)_ s, `shield_brake` = _(điền)_ m/s² → tỷ lệ va chạm trên 36 kịch bản kiểm tra tách riêng (*held-out*) giảm xuống _(điền)_ (điểm vòng kín = _(điền)_).
- **Quyết định cuối cùng của Cổng phát hành 6 quy tắc (`results/release_sheet.json`):**
  - `v2_monolith`: quyết định = _(điền)_, các quy tắc bị chặn = _(điền)_.
  - `v2_dagger_only`: quyết định = _(điền)_, các quy tắc bị chặn = _(điền)_.
  - `v2_staged_patch`: quyết định = _(điền)_, các quy tắc bị chặn = _(điền)_.
  - Phương án được chọn triển khai `selected_candidate` = _(điền)_ (`action` = _(điền)_).
- Đường cong `latency_stress_curve` trong `results/cp5_release_gate.json` (thành công của `v1`, `v2` chưa vá và `v2` đã vá ở `0 / 100 / 200 ms`) bạn đo được là: _(điền)_. Đường cong này phẳng hay có tụt, và vì sao (gợi ý: so với độ trễ nhận diện và việc bỏ sót vật cản)? _(điền)_ Quy tắc `R6` đạt có đủ để kết luận hệ thống chịu được độ trễ lớn hơn không? _(điền)_
- Bốn lỗi cài sẵn `B1`, `B2`, `B3`, `B4` đã sửa ở đâu và nếu để sót sẽ làm sai lệch phiếu phát hành thế nào? _(điền)_

## 6. Đối chiếu dự đoán, giải thích và lộ trình khắc phục

- Đối chiếu 5 dự đoán ở mục 1 với kết quả sau khi chạy `python run.py all` (dự đoán nào đúng, nào lệch, và vì sao, dựa trên số đo từ dữ liệu `MSHV` của bạn): _(điền)_
- Giải thích vì sao phát lại cứng (`replay`) có thể loại nhầm cả planner an toàn, và giới hạn lực phanh của `PercMLP` ảnh hưởng thế nào đến kết quả: _(điền)_
- Giải thích vì sao 90 đoạn log tự nhiên chỉ phủ chưa tới nửa miền vận hành, và ý nghĩa của số cặp bất đồng (`discordant_pairs`): _(điền)_
- Lộ trình khắc phục đề xuất trước lần phát hành tiếp theo (cần thu thêm dữ liệu lát cắt nào, chạy thử song song ở chế độ bóng *shadow mode* ra sao, và khi nào mới cần lo về độ trễ truyền lệnh): _(điền)_
