# Literatür notu: ölçü takımı tanıma, değişken geometri ve kapanmayla bağlama

Tarih: 2026-12-02 · Bağlantılı deney: `../baglama_kapanma/RAPOR.md`

> Kaynak bilgileri bellekten yazıldı, bu oturumda doğrulanmadı. Kullanmadan önce künyeleri kontrol et.

## Bizim fikrin karşılığı

**Ölçü takımı tanıma ("dimension set recognition").** Teknik resim anlama literatüründe bir ölçü, birlikte
tanınması gereken bir takımdır: ölçü sayısı (metin), ölçü çizgisi, oklar ya da tikler, uzatma (kılavuz) çizgileri
ve ölçülen geometri öğesi. Dori'nin ölçülendirme analizi çalışmaları (ör. "Dimensioning analysis: toward automatic
understanding of engineering drawings", Communications of the ACM, 1992) ve Dori–Tombre'nin teknik resimden CAD
modeline geçiş üzerine değerlendirmesi (Computer-Aided Design, 1995) bu çerçeveyi kurar.

- Bizim "sayı–duvar bağlaması" bu takımın sayı → geometri ayağı.
- Ürünün tik/ölçü işaretiyle bağlaması (geometrik yol) takımın ok/tik ayağına karşılık geliyor.
- Eksik olan ayak, ölçü/kılavuz çizgisinin takip edilmesi.

**Değişken geometri ("variational geometry").** Geometri, boyutlar ve kısıtlar arasındaki bağıntıları bir denklem
sistemi olarak tutar. Ölçüler değişince şekil denklemlerin çözümüyle yeniden kurulur (Light & Gossard, "Modification
of geometric models through variational geometry", Computer-Aided Design, 1982; parametrik CAD'in temeli).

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

Kullanıcının önerisi: "engineering-drawing-segmenter" OpenCV yaklaşımı. Bu oturumda incelenmedi; adını ve yöntemini
doğrulamak gerekiyor.

- **Fikir:** Ölçü/kılavuz çizgilerini mürekkepten ayırıp takip etmek; sayıdan çıkan çizgiyi duvara ya da tike kadar
  izlemek.
- **Neden gerekli:** Deneyde 02'nin "15" ve "90" sayısının doğru duvarı aday listesinde bile değildi. Sayı uzakta ve
  eğri bir kılavuz çizgiyle bağlı (hata analizinde S9). Yakınlıkla aday üretmek bunu bulamaz; çizgiyi takip etmek
  doğrudan aday üretir.
- **Faz 3 bağlantısı:** Çok odalı planlarda iç ölçüler ve köşegenler çoğalıyor. Takım tanıma (sayı + çizgi +
  geometri) ile değişken geometri (birden fazla oda için kapanma ve ortak duvar denklemleri) birlikte ele alınmalı.
