# İlanOkur: kurulum, çalıştırma, test, değerlendirme ve ölçüm komutları.
# Gerekenler: Docker (Compose v2), make ve curl. Windows'ta Git Bash içinde çalıştırın.
# Ders deposundaki hafta15_proje/proje_sablonu/Makefile örnek alındı (codekyha/MBBO205, MIT).
# Kullanım sırası: make kur -> make model -> make demo
# Not: Tarif satırlarında (komutlarda) Türkçe karakter kullanmayın; Windows'taki make bunları bozar.

COMPOSE   ?= docker compose
MODEL_ADI ?= llama3.2:3b
export MODEL_ADI
# Araç konteyneri rapor/ klasörüne bu bilgisayarın kullanıcısı olarak yazsın (Linux'ta izin sorunu olmasın).
export YEREL_KULLANICI := $(shell id -u 2>/dev/null || echo 0):$(shell id -g 2>/dev/null || echo 0)
ARACLAR = $(COMPOSE) --profile araclar run --rm
# make degerlendir hangi yapılandırmaları çalıştırsın: temel (regex) ve C (çalışan sistem).
# Yalnız regex için: make degerlendir YAPILANDIRMA=temel (model gerekmez, birkaç saniye sürer).
YAPILANDIRMA ?= temel,C

.DEFAULT_GOAL := yardim
.PHONY: yardim kur model demo test degerlendir guvenlik olcum durdur loglar

yardim: ## Komutların listesi
	@grep -E '^[a-z]+:.*## ' Makefile | sed 's/:.*## /\t/'

kur: ## İmajları derler, servisleri başlatır ve hepsi sağlıklı olana kadar bekler
	$(COMPOSE) --profile araclar build
	$(COMPOSE) up -d --wait

model: ## Modeli adlandırılmış hacme indirir (inmişse yalnız doğrular)
	$(COMPOSE) up -d --wait ollama
	$(COMPOSE) exec -T ollama ollama pull $(MODEL_ADI)

demo: ## Sistemi başlatır, sağlık kontrolü ve örnek bir istek yapar
	$(COMPOSE) up -d --build --wait
	$(COMPOSE) ps
	curl -fsS http://localhost:8080/api/saglik; echo
	curl -fsS -X POST http://localhost:8080/api/cikar -H "Content-Type: application/json" --data-binary @veri/ornek_istek.json; echo
	@echo "PC: http://localhost:8080  |  Telefon (ayni Wi-Fi): http://<PC-IP-adresi>:8080"

test: ## pytest testleri; model taklit edilir, Ollama gerekmez
	$(ARACLAR) --no-deps araclar python -m pytest -q -p no:cacheprovider tests

degerlendir: ## Test kümesini regex temel ve çalışan sistemle çalıştırır -> rapor/metrikler.md (~10 dk)
	$(COMPOSE) up -d --wait
	$(ARACLAR) -e YAPILANDIRMA=$(YAPILANDIRMA) araclar python -m degerlendirme.degerlendir

guvenlik: ## 12 güvenlik vakasını çalışan sistemde dener -> rapor/guvenlik.md (~3 dk)
	$(COMPOSE) up -d --wait
	$(ARACLAR) araclar python -m degerlendirme.guvenlik

olcum: ## En az 20 istekle gecikme ve token/s ölçer, bellek kullanımını ekler -> rapor/olcum.md
	$(COMPOSE) up -d --wait
	$(ARACLAR) araclar python -m degerlendirme.olcum
	docker stats --no-stream --format "table {{.Name}}\t{{.CPUPerc}}\t{{.MemUsage}}" >> rapor/olcum.md
	@printf '```\n' >> rapor/olcum.md
	@tail -n 6 rapor/olcum.md

durdur: ## Servisleri durdurur; model hacmi silinmez
	$(COMPOSE) down

loglar: ## Servis günlüklerini izler (çıkmak için Ctrl+C)
	$(COMPOSE) logs -f --tail=50
