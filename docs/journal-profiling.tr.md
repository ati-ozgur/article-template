# Dergi profili çıkarma

**Derginizi yazmaya başlamadan önce seçin, çünkü okuyucuları ve kuralları makalenizi şekillendirir.**
Dergi profili çıkarmanın iki kısmı vardır: önce derginin konunuza uyup uymadığını kontrol edin, sonra dergi hakkındaki bilgileri toplayın.
Birinci kısmı 2-3 dergi için, ikinci kısmı yalnızca seçtiğiniz dergi için yapın.
İlk 2-3 dergiyi bulmak için [dergi bulma araçlarını](journal-finder.tr.md) kullanabilirsiniz.

## Karar

```mermaid
flowchart TD
  A([2-3 dergi seçin]) --> B[Her dergide son 5 yılın<br>benzer makalelerini arayın]
  B --> C{Kaç uygun<br>makale var?}
  C -- 5 veya daha fazla --> D[Dergi uygun]
  C -- 3 veya 4 --> E{Danışmanınız<br>onaylıyor mu?}
  C -- 0 ile 2 arası --> F[Nedenini yazın ve<br>başka bir dergi deneyin]
  E -- Evet --> D
  E -- Hayır --> F
  F --> B
  D --> G[En iyi dergiyi<br>danışmanınızla seçin]
  G --> H[Kısım 2: bilgilerini toplayın]
  H --> I{Kurallarına<br>uyabilir misiniz?}
  I -- Evet --> J([Bu dergi için yazın])
  I -- Hayır --> K[Uygun olan sıradaki dergiye geçin]
  K --> H
```

## Kısım 1: dergi uygun mu?

Dergide yönteminizle veya alanınızla ilgili güncel makale yoksa dergi makaleniz için uygun değildir.
Editör makaleyi büyük olasılıkla hakeme göndermeden reddeder (desk reject).

### Ön arama

Her dergi için şunları yazın:

| Ne                       | Yanıtınız                                            |
|--------------------------|------------------------------------------------------|
| Dergi                    | Adı ve bağlantısı                                    |
| Makalenizin konusu       | Bir cümle                                            |
| Arama kelimeleri         | Örneğin "genetik algoritma" ve "çizelgeleme"         |
| Nerede aradınız          | Derginin kendi sayfası, DergiPark, Google Scholar    |
| Arama tarihi             |                                                      |
| Sonuç sayısı             | Son 5 yıldan                                         |

### 5 güncel makale

Dergide sizinkine benzeyen 5 makale bulun.
Bunları baştan sona okumanız gerekmez: burada başlık ve özet yeterlidir.

| Makale (DOI ile)   | Yıl  | Aynı olan nedir: yöntem, problem veya alan? | Benzerlik, bir cümleyle          |
|--------------------|------|---------------------------------------------|----------------------------------|
| 1.                 |      |                                             |                                  |
| 2.                 |      |                                             |                                  |
| 3.                 |      |                                             |                                  |
| 4.                 |      |                                             |                                  |
| 5.                 |      |                                             |                                  |

- **5 veya daha fazla uygun makale**: dergi uygundur.
- **3 veya 4**: danışmanınıza sorun.
- **3'ten az**: başka bir dergi deneyin.

Bu makaleleri `article/references/target-journal.bib` dosyasına ekleyin: 3-5 tanesine Introduction bölümünde atıf yapacaksınız.
Atıf yapmadan önce her makalenin en azından özetini, yöntemini ve bulgularını okuyun.

### Elenen dergiler

Bir derginin neden uymadığını yazın; böylece kimse onu yeniden kontrol etmez.

| Dergi   | Neden  | Tarih |
|---------|--------|-------|
|         |        |       |

## Kısım 2: dergi hakkında bilgiler

Bu tabloyu seçtiğiniz dergi için doldurun.
Değeri, bulduğunuz sayfanın bağlantısını ve tarihi yazın.

| Grup             | Soru                                                            | Değer, bağlantı ve tarih |
|------------------|-----------------------------------------------------------------|--------------------------|
| **Dizin**        | TR Dizin'de mi?                                                 |                          |
|                  | Scopus'ta veya Web of Science'ta mı, hangi çeyreklikte (quartile)? |                       |
| **Dil**          | Türkçe mi, İngilizce mi, ikisi de mi?                           |                          |
|                  | Türkçe makale için İngilizce başlık ve özet gerekiyor mu?       |                          |
| **Yapay zeka politikası** | Neye izin veriliyor?                                   |                          |
|                  | Neyi, nerede beyan etmelisiniz?                                 |                          |
| **Süre**         | İlk karar (kabul veya ret) kaç gün sürüyor?                     |                          |
|                  | Kabul kaç gün sürüyor?                                          |                          |
|                  | Kabul oranı nedir?                                              |                          |
| **Ücret**        | Ücret var mı, ne zaman ödeniyor?                                |                          |
|                  | Açık erişimli mi?                                               |                          |
| **Kurallar**     | Size hangi makale türü uygun?                                   |                          |
|                  | Makale ve özet için sınırlar nedir?                             |                          |
|                  | Hangi atıf stili?                                               |                          |
|                  | Hakemlik kör mü, yani adlarınızı gizlemeniz gerekiyor mu?       |                          |
|                  | Etik kurul onayı veya beyanı gerekiyor mu?                      |                          |
|                  | Veriyi veya kodu paylaşmanız gerekiyor mu?                      |                          |
| **Şablon**       | Word mü, LaTeX mi? Şablonun bağlantısını ekleyin.               |                          |
| **Okuyucular**   | Yönteminizi biliyorlar mı, yoksa Background bölümü gerekiyor mu? |                         |

- **Yapay zeka politikası derginin kendi sayfasından alınmalıdır**, hiçbir zaman hafızadan veya bir yapay zeka aracının yanıtından değil.
  Derginin politikası yoksa yayıncısının sayfasına bakın veya editöre sorun.
- **Tahmin etmeyin.**
  Dergi bir değeri yayımlamıyorsa "yayımlanmamış" yazın.
- **Süre**: dergi vermiyorsa 5 makaledeki tarihlere bakın: birçoğunda geliş ve kabul tarihleri yazar.
- **Şablon**: çoğu dergi Quarto şablonu değil, Word veya LaTeX şablonu verir.
  Makalenizi burada Quarto ile yazın, Word veya LaTeX çıktısı alın ve göndermeden önce derginin şablonuna aktarın.

### Nereye bakmalı

- [TR Dizin](https://search.trdizin.gov.tr): TR Dizin'deki dergiler ve makaleler.
- [DergiPark](https://dergipark.org.tr): birçok Türk dergisinin sayfaları ve kuralları.
- [Scopus Sources](https://www.scopus.com/sources) ve [Web of Science Master Journal List](https://mjl.clarivate.com): dergi bu dizinde mi?
- [SCImago Journal Rank](https://www.scimagojr.com): Scopus verisinden hesaplanan çeyreklikler.

Bir dergi bir yıl dizinde olup ertesi yıl çıkarılabilir; bu yüzden yalnızca derginin sayfasındaki logoya değil, dizinin kendisine bakın.

## Sonraki adım

[Makalenin yapısı olan IMRaD](imrad.tr.md) ile devam edin.
