# Fero Radar — Railway Deploy

Binance Futures pump/dump sinyallerini gerçek zamanlı izleyen tek sayfalık uygulama.

## Railway'e Deploy

1. Bu klasörü bir GitHub reposuna push edin
2. [railway.com](https://railway.com) → New Project → Deploy from GitHub Repo
3. Repo seçin, otomatik build başlar
4. Deploy tamamlandığında size bir `*.railway.app` URL verilir

## Environment Variables (opsiyonel)

Railway dashboard → Variables sekmesinden ayarlayabilirsiniz:

| Değişken | Default | Açıklama |
|---|---|---|
| `APP_NAME` | Fero Radar | Sayfa başlığı |
| `RADAR_MIN_CHG_3M` | 1.1 | 3 dakika min % değişim |
| `RADAR_FAST_STRIKE_CHG` | 1.5 | Flash sinyal min % |
| `RADAR_POLL_SECONDS` | 1 | Binance sorgu sıklığı |

## Özellikler

- **Live Signals** — PUMP/DUMP sinyalleri (FLASH ve CONFIRMED modları)
- **Top 5** — 1 saatteki en aktif coinler
- **Milk Coin** — İlk kez yeşile giren coinler (sesli bildirim)
