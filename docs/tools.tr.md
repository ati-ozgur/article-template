# Araçlar

**Bu ücretsiz araçlar kaynaklar, tablolar ve diyagramlar için size yardımcı olur.**

| Araç                                                          | Ne için                                       | Sonuç nereye konur        |
|---------------------------------------------------------------|-----------------------------------------------|---------------------------|
| [JabRef](https://www.jabref.org/)                             | Kaynakları toplamak, kontrol etmek ve düzenlemek | `article/references/`  |
| [Tables Generator](https://www.tablesgenerator.com/latex_tables) | Excel veya CSV verisinden tablo yapmak     | `article/tables/`         |
| [Mermaid](https://mermaid.js.org/)                            | Metin yazarak diyagram çizmek                 | Bölümün dosyasına         |

## JabRef: kaynaklar

JabRef, kaynaklarınızın bulunduğu BibTeX dosyalarını (`.bib`) düzenleyen bir bilgisayar programıdır.

1. [jabref.org](https://www.jabref.org/) adresinden kurun.
2. `article/references/` içindeki bir dosyayı açın, örneğin `references.bib`.
3. Makalenin DOI'sini kopyalayıp listeye yapıştırın: JabRef [kaydı doldurur](https://docs.jabref.org/collect/add-entry-using-an-id).
4. Kaydı makalenin web sayfasıyla karşılaştırın: yazarlar, başlık, dergi ve yıl.
5. Atıf anahtarını (citation key) oluşturun.
   Bu şablonun dosyalarında anahtar kalıbı hazırdır, bu yüzden anahtar `Swales2014Create` gibi görünür: yazar, yıl ve başlığın ilk önemli kelimesi.
6. Metinde `[@Swales2014Create]` ile atıf yapın.

**Makaleyi göndermeden önce** *Quality → Check integrity* ve *Quality → Find duplicates* komutlarını kullanın.

Yeni bir `.bib` dosyası eklerseniz onu `article/_quarto.yml` içindeki `bibliography:` listesine de ekleyin.

## Tables Generator: tablolar

[Tables Generator](https://www.tablesgenerator.com/latex_tables), Excel'deki veya CSV dosyasındaki veriyi tablo metnine dönüştüren bir web sayfasıdır.
İhtiyacınız olan biçimi seçin:

- **[Markdown](https://www.tablesgenerator.com/markdown_tables)**: bu şablondaki makale için.
  Markdown tabloları hem PDF hem Word çıktısında çalışır.
- **[LaTeX](https://www.tablesgenerator.com/latex_tables)**: doğrudan bir derginin LaTeX şablonunda yazıyorsanız.
  LaTeX tabloları Word çıktısında görünmez.

Her tabloyu `article/tables/` içinde kendi dosyasına koyun ve altına başlık ve etiket ekleyin:

```text
| Algoritma          | Medyan | En iyi |
|:-------------------|-------:|-------:|
| Genetik algoritma  |     12 |     10 |
| Açgözlü algoritma  |     15 |     15 |

: İki algoritmanın sonuçları {#tbl-results}
```

Metinde `@tbl-results` ile gönderme yapın.
Daha fazlası için [Quarto tablo kılavuzuna](https://quarto.org/docs/authoring/tables.html) bakın.

Sonuçlarınızın sayılarını elle kopyalamayın: `code/run_experiment.py` dosyasındaki gibi, tabloyu programınız yazsın.

## Mermaid: diyagramlar

[Mermaid](https://mermaid.js.org/) ile diyagramı metin olarak yazarsınız, çizimi araç yapar.
Diyagramı hızla değiştirebilirsiniz ve git neyin değiştiğini gösterir.

Bu metin:

```text
flowchart LR
  A([Başla]) --> B[Çözümler üret]
  B --> C{Yeterince iyi mi?}
  C -- Hayır --> B
  C -- Evet --> D([Dur])
```

şu diyagramı verir:

```mermaid
flowchart LR
  A([Başla]) --> B[Çözümler üret]
  B --> C{Yeterince iyi mi?}
  C -- Hayır --> B
  C -- Evet --> D([Dur])
```

1. Diyagramınızı, siz yazarken sonucu gösteren [Mermaid Live Editor](https://mermaid.live) içinde deneyin.
2. Metni, etiket ve başlıkla birlikte bölüm dosyanızdaki bir `{mermaid}` bloğuna kopyalayın.
   Örnek için `article/sections/methods/genetic-algorithm/_background.qmd` dosyasına bakın.
3. Metinde gönderme yapın, örneğin `@fig-ga-flow` ile.

Daha fazla yardım: [Mermaid akış şemaları](https://mermaid.js.org/syntax/flowchart.html) ve [Quarto'da diyagramlar](https://quarto.org/docs/authoring/diagrams.html).
PDF ve Word çıktısında Quarto'nun diyagramları çizebilmesi için bilgisayarınızda Chrome veya Chromium olmalıdır.

## İlgili kılavuzlar

- [Dergi bulma araçları](journal-finder.tr.md): makaleniz için dergi bulun.
- [Dergi profili çıkarma](journal-profiling.tr.md): derginin uygun olup olmadığını kontrol edin ve kurallarını toplayın.
