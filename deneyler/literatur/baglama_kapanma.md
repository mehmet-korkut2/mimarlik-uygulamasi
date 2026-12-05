# Literatür notu: ölçü takımı tanıma, değişken geometri ve kapanmayla bağlama

Tarih: 2026-12-02 · Bağlantılı deney: `../baglama_kapanma/RAPOR.md`

> Künyeler 2026-12-02'de web'de kontrol edildi; durumları aşağıdaki "Kaynaklar" bölümünde.

## Bizim fikrin karşılığı

**Ölçü takımı tanıma ("dimension set recognition").** Teknik resim anlama literatüründe bir ölçü, birlikte
tanınması gereken bir takımdır: ölçü sayısı (metin), ölçü çizgisi, oklar ya da tikler, uzatma (kılavuz) çizgileri
ve ölçülen geometri öğesi. Dori'nin ölçülendirme analizi (Dori 1992) ve ölçü grameri çalışmaları ile Dori–Tombre'nin
teknik resimden CAD modeline geçiş değerlendirmesi (1995) bu çerçeveyi kurar.

- Bizim "sayı–duvar bağlaması" bu takımın sayı → geometri ayağı.
- Ürünün tik/ölçü işaretiyle bağlaması (geometrik yol) takımın ok/tik ayağına karşılık geliyor.
- Eksik olan ayak, ölçü/kılavuz çizgisinin takip edilmesi.

**Değişken geometri ("variational geometry").** Geometri, boyutlar ve kısıtlar arasındaki bağıntıları bir denklem
sistemi olarak tutar. Ölçüler değişince şekil denklemlerin çözümüyle yeniden kurulur (Lin, Gossard ve Light 1981;
Light ve Gossard; parametrik CAD'in temeli).

- Bizim kapanma koşulu (Σ yön × boy = 0) bu sistemin en basit hali: dik açılı tek bir çokgen için iki denklem.
- Seçici, ölçülerin geometriye atanmasını denklemleri en iyi sağlayan çözüme göre seçiyor.
- Eleyici, sağlamayanları eşikle eliyor.
- Değişken geometri gözüyle kör nokta da açık: iki denklem, aynı yönlü kenarlar arasındaki takası ayırt edemez.
  Ek kısıt (köşegen, iç duvar, kapı genişliği, ölçek ipucu) olmadan bu belirsizlik kalır.

## Uyarlamamız ve farkı

- **Kapsam:** Literatürde ölçü takımları çoğunlukla temiz, makine çizimi teknik resimlerde ve ok uçlu ölçü
  çizgileriyle tanınıyor. Bizde el çizimi, ölçeksiz röleve krokisi var: sayı duvarın yanına yazılıyor, tik ya da
  çizgi çoğu zaman yok ya da eğri.
- **Hatalı ölçü:** Değişken geometri ölçülerin doğru olduğunu varsayar. Röleve krokisinde ölçüler hatalı
  olabilir; 01–02'de mimar doğruladı. Bu yüzden "en iyi kapatan" yerine eşikli eleme (eleyici) ve kapanmayan
  çizimi işaretlemek gerekiyor. Eşiğin mimarın röleve toleransından gelmesi bu farkın sonucu.

## Faz 3 adayı: ölçü çizgisi takibi

Kullanıcının önerisi: "engineering-drawing-segmenter" OpenCV yaklaşımı. Web'de Hugging Face'te
`Pranayp/engineering-drawing-segmenter` adıyla bulundu; GitHub deposu bulunamadı. Sayfadaki açıklamaya göre:
- Teknik resmi geometri, ölçü ve metin maskelerine ayırıyor.
- Küçük üçgen ok uçlarını, çizgi kalınlığını ve Hough çizgi bulmayı kullanıyor; ok ucuna bağlı çizgileri takip
  ediyor.
- Eğitim gerektirmiyor.

**Bizim için uyarı:** Röleve krokilerinde ok ucu yok, çoğunlukla tik ya da hiçbir şey var. Hough el çizimi
çizgilerde de zayıf; 03–07 deneyinde 06'nın duvarlarını kaçırmış, 07'de defter çizgilerini bulmuştu
(`../konum_florence/RAPOR_03_07.md` bölüm 11). Yöntem olduğu gibi değil, "sayıdan çıkan çizgiyi izle" fikri olarak
alınmalı.

Benzer işler:
- **Image2CAD** (GitHub, YChuan1115): ölçü çizgisi bulma modülü var; OpenCV 3.4 ve Tesseract.
- **arXiv 2212.00290:** konturları, ölçü takımlarını ve metni grafik sinir ağıyla (GCN) ayırıyor; öğrenen bir
  alternatif.

- **Fikir:** Ölçü/kılavuz çizgilerini mürekkepten ayırıp takip etmek; sayıdan çıkan çizgiyi duvara ya da tike kadar
  izlemek.
- **Neden gerekli:** Deneyde 02'nin "15" ve "90" sayısının doğru duvarı aday listesinde bile değildi. Sayı uzakta ve
  eğri bir kılavuz çizgiyle bağlı (hata analizinde S9). Yakınlıkla aday üretmek bunu bulamaz; çizgiyi takip etmek
  doğrudan aday üretir.
- **Faz 3 bağlantısı:** Çok odalı planlarda iç ölçüler ve köşegenler çoğalıyor. Takım tanıma (sayı + çizgi +
  geometri) ile değişken geometri (birden fazla oda için kapanma ve ortak duvar denklemleri) birlikte ele alınmalı.

## Kaynaklar (2026-12-02 web kontrolü)

| Künye | Durum |
|---|---|
| D. Dori, "Dimensioning analysis: toward automatic understanding of engineering drawings", *Communications of the ACM* 35(10), 92–103, 1992. doi:10.1145/135239.135245 | **Doğrulandı** (dergi, cilt, sayfa, DOI) |
| D. Dori, K. Tombre, "From engineering drawings to 3D CAD models: are we ready now?", 1995. doi:10.1016/0010-4485(95)91134-7 | **Kısmen doğrulandı:** başlık, yazarlar, yıl, DOI; dergi adı (Computer-Aided Design) DOI önekinden çıkarıldı, cilt ve sayfa doğrulanmadı |
| R. Light, D. Gossard, "Modification of geometric models through variational geometry", *Computer-Aided Design*, 1982 | **Doğrulanmadı:** bu başlık ve dergi aramada bulunamadı |
| V. C. Lin, D. C. Gossard, R. A. Light, "Variational geometry in computer-aided design", SIGGRAPH 1981, s. 171–177 | **Doğrulandı:** aynı grubun bulunan çalışması, değişken geometri için bunu kullan |
| R. A. Light, D. C. Gossard, "Variational geometry: a new method for modifying part geometry for finite element analysis", *Computers & Structures* 17(5–6), 903–909, 1983 | **Doğrulandı** |
| Pranayp/engineering-drawing-segmenter (Hugging Face) | **Bulundu;** GitHub deposu bulunamadı, kod incelenmedi |

Bağlantılar: [scilit (Dori 1992)](https://scilit.com/publications/af8feaca9723a521f0ba20758ae4ce1a),
[zhenzhi (Dori–Tombre)](https://data.zhenzhi.com/details/1/988797635),
[SIGGRAPH tarihçesi (Lin, Gossard, Light 1981)](https://history.siggraph.org/?p=106401),
[structurae (Light, Gossard 1983)](https://structurae.net/en/literature/journal-article/variational-geometry-a-new-method-for-modifying-part-geometry-for-finite-element-analysis),
[Hugging Face](https://huggingface.co/datasets/Pranayp/engineering-drawing-segmenter),
[Image2CAD](https://github.com/YChuan1115/Image2CAD), [arXiv 2212.00290](https://arxiv.org/abs/2212.00290).
