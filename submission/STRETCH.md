# Báo cáo Mở rộng (Stretch · ST1 & ST2) · Lab Day 28 (`t4d28`)

- **MSHV:** 2A202604111
- **Họ và tên:** Phạm Ngọc Long

## ST1 (+5 điểm) · Khoảng tin cậy Bootstrap theo cụm cảnh (`stretch/cluster_bootstrap.py`)

Chạy trên 60 kịch bản trong `data/my_data/scenarios.npz` nhóm thành **15 cụm cảnh** (`cluster_id`, mỗi cụm 4 kịch bản) với `n_boot = 1000`, `seed = 0`, tái sử dụng `starter.diagnosis.scene_cluster_bootstrap_ci`:

| Ứng viên | Thành công | Wilson 95 % (độ rộng) | Episode Bootstrap 95 % (độ rộng) | Scene-Cluster Bootstrap 95 % (độ rộng) | Tỷ số rộng Cluster / Episode |
|---|---|---|---|---|---|
| `v1` (`SafeRule`) | `0,850` | `[0,7389, 0,9190]` (`0,1802`) | `[0,7667, 0,9333]` (`0,1667`) | `[0,7167, 0,9667]` (`0,2500`) | **1,50×** |
| `v2_monolith` (`PercMLP`) | `0,500` | `[0,3773, 0,6227]` (`0,2453`) | `[0,3667, 0,6167]` (`0,2500`) | `[0,3667, 0,6333]` (`0,2667`) | **1,07×** |
| `v2_staged_patch` (`PercMLP_plus`) | `0,983` | `[0,9114, 0,9971]` (`0,0856`) | `[0,9500, 1,0000]` (`0,0500`) | `[0,9500, 1,0000]` (`0,0500`) | **1,00×** |

**Nhận xét:** Trên `v1`, khi các kịch bản trong cùng một cụm cảnh có tương quan, *episode bootstrap* (giả định độc lập) cho khoảng tin cậy hẹp hơn giả tạo (`0,1667`), trong khi *scene-cluster bootstrap* mở rộng đúng độ bất định lên `0,2500` (gấp `1,50×`). Trên `v2_staged_patch` (`59/60` đạt), do chỉ có duy nhất 1 lượt trượt ở 1 cụm nên cả hai phương pháp bootstrap đều chạm trần `[0,95, 1,00]`.

## ST2 (+5 điểm) · Săn biên va chạm hiếm bằng Cross-Entropy Method (`stretch/cem_hunter.py`)

Tìm tổ hợp `(v_init, gap_cut, extra_delay_s)` làm `PercMLP_plus` va chạm hoặc `min_ttc < 0,4 s` với ngân sách **120** lượt gọi `lib.sim.run_episode` (`6` vòng × `20` mẫu cho CEM, `seed = 42`), đối chiếu với **Monte Carlo ngẫu nhiên đều** (`120` lượt):

| Dải `extra_delay_s` | Phương pháp | Số ca nguy hiểm / va chạm | Tỷ lệ phát hiện | Diễn biến theo vòng CEM (`per_iter_hazardous`) | Tâm hội tụ cuối `final_mu` `(v_init, gap_cut, extra_delay_s)` |
|---|---|---|---|---|---|
| `0,0 – 0,2 s` | Monte Carlo | `5 / 120` (`5` va chạm) | `4,17 %` | — | — |
| `0,0 – 0,2 s` | **CEM** | **`54 / 120`** (`54` va chạm) | **`45,00 %`** | `[2, 4, 9, 12, 12, 15]` | `(2,0169, 0,8817, 0,1308)` |
| `0,0 – 0,8 s` | Monte Carlo | `40 / 120` (`40` va chạm) | `33,33 %` | — | — |
| `0,0 – 0,8 s` | **CEM** | **`95 / 120`** (`95` va chạm) | **`79,17 %`** | `[5, 18, 20, 18, 15, 19]` | `(2,1670, 1,1173, 0,4632)` |

**Nhận xét trung thực:**
- Trong cùng ngân sách 120 lượt, **CEM** phát hiện số ca nguy hiểm cao gấp **10,8×** so với Monte Carlo ở dải trễ nhỏ (`54` so với `5`) và **2,38×** ở dải trễ rộng (`95` so với `40`), hội tụ nhanh về vùng vận tốc cao và khoảng hở cắt ngang hẹp.
- Ở dải `extra_delay_s <= 0,2 s`, trục độ trễ ảnh hưởng rất ít (`worst_case` có thể xảy ra ngay tại `extra_delay_s = 0,0088 s` khi `v_init = 2,1121 m/s`, `gap_cut = 0,8 m`); khi mở rộng dải lên `0,0–0,8 s`, độ trễ lớn (`~0,46–0,61 s`) bắt đầu kéo ranh giới khoảng hở va chạm rộng thêm (`gap_cut ~ 1,10 m`).
