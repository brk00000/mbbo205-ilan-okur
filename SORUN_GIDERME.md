# Sorun giderme

Kurulum ve çalıştırma sırasında karşılaşılabilecek sorunlar ve çözümleri. Komutlar Windows'ta Git Bash'te, Linux ve macOS'ta terminalde çalıştırılır. Kurulum adımları README.md dosyasında.

## 1. Docker Desktop açık değil

Belirti: make kur, make demo ya da docker compose komutları "failed to connect to the docker API" veya "Cannot connect to the Docker daemon" hatası veriyor.

Çözüm: Docker Desktop'ı açın ve "Engine running" yazısı görünene kadar bekleyin (1-2 dakika sürebilir). Sonra komutu yeniden çalıştırın.

## 2. Windows'ta "make: command not found"

Belirti: Git Bash'te make yazınca "bash: make: command not found" hatası çıkıyor.

Çözüm: PowerShell'de şu komutla make'i kurun, sonra Git Bash'i kapatıp yeniden açın:

    winget install ezwinports.make

make olmadan da çalıştırabilirsiniz:

- make kur ya da make demo yerine: docker compose up -d --build --wait
- make model yerine (sistem açıkken): docker compose exec ollama ollama pull llama3.2:3b
- make durdur yerine: docker compose down

## 3. 8080 portu başka bir programda

Belirti: "port is already allocated" ya da "ports are not available" hatası çıkıyor, web servisi başlamıyor.

Çözüm: 8080 portunu kullanan programı kapatın. Hangi programın kullandığını görmek için PowerShell'de şu komutu çalıştırın. Satırın sonundaki sayı o programın PID'idir; Görev Yöneticisi'nin "Ayrıntılar" sekmesinde bu numarayla bulup kapatabilirsiniz.

    netstat -ano | findstr :8080

Programı kapatamıyorsanız docker-compose.yml dosyasında web servisindeki "8080:80" satırını "8081:80" yapın ve sistemi http://localhost:8081 adresinden açın.

## 4. İlk istek çok uzun sürüyor

Belirti: Sistem açıldıktan sonraki ilk istek 45 saniye kadar sürüyor.

Neden: Model ilk istekte diskten belleğe yükleniyor ve sistem istemini baştan okuyor. Sonraki istekler GPU'suz bir bilgisayarda yaklaşık 10-19 saniye sürüyor (ölçüm: rapor/olcum.md). Model son istekten sonra 30 dakika bellekte kalır; bu sürede istek gelmezse sıradaki istek yine yavaş olur.

Çözüm: Bu normaldir. Tanıtımdan önce bir örnek ilan gönderip modeli belleğe yükleyin.

## 5. "Modeli henüz indirilmemiş" hatası

Belirti: Arayüzde "'llama3.2:3b' modeli henüz indirilmemiş. Önce 'make model' çalıştırın." yazıyor.

Çözüm: make model komutunu bir kez çalıştırın. Yaklaşık 2 GB indirir ve internet gerekir. Model Docker hacminde saklanır; make durdur ile durdurup yeniden başlattığınızda tekrar indirilmez.

## 6. "Model servisine ulaşılamadı"

Belirti: Arayüzde "Model servisine ulaşılamadı. Biraz sonra tekrar deneyin." yazıyor.

Çözüm: docker compose ps ile servislerin durumuna bakın. ollama "healthy" değilse make loglar ile günlükleri inceleyin (çıkmak için Ctrl+C). Çoğu zaman make demo ile servisleri yeniden başlatmak yeterlidir. Bilgisayarın belleği azsa diğer programları kapatın: ollama, model yüklüyken yaklaşık 4,5 GB bellek kullanıyor.

## 7. Telefondan açılmıyor

Belirti: Telefonun tarayıcısında http://PC-IP-adresi:8080 adresi açılmıyor.

Çözüm:

- Telefon ve bilgisayar aynı Wi-Fi ağına bağlı olmalı.
- Bilgisayarın IP adresini PowerShell'de ipconfig komutuyla bulun ("IPv4 Address" satırı).
- Windows Güvenlik Duvarı'nda 8080 portuna gelen bağlantılara izin verin.
- Kampüs Wi-Fi'ı cihazların birbirine bağlanmasını engelleyebilir. O zaman telefonun erişim noktasını (hotspot) açıp bilgisayarı ona bağlayın.

## 8. "Metin çok uzun" hatası

Belirti: "Metin çok uzun (... karakter). En çok 2000 karakter gönderebilirsiniz." yazıyor.

Çözüm: İlan metni en çok 2000 karakter olabilir. İlanın yalnız ev bilgilerini içeren kısmını yapıştırın.
