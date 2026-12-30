# Handoff: Tablo ve şekilleri sığdıran filtre, çıktı dosyası adı

Bu not, KHO-YL-GA-Nobet makalesinde yapılan iki değişikliği ana makale şablonuna taşıyacak ajan içindir.
İlk bölümler `fit-tables.lua` filtresini, "Çıktı dosyası adı" bölümü `output-file` ayarını anlatır.
Tarih: 2026-12-30.

## Amaç

Quarto, Markdown tablolarını LaTeX'e `longtable` olarak çevirir.
`longtable` sayfalar arasında bölünür ve `adjustbox` ya da `\resizebox` içine konamaz.
Bu makalede bir tablo iki sayfaya bölünüyor, bir tablo da sağ kenardan taşıyordu.

`fit-tables.lua` filtresi PDF çıktısında iki şey yapar:

- Tabloları `adjustbox` içinde bölünmeyen bir `tabular` olarak yazar.
- Şekil görsellerini `\adjustbox` içine alır.

İkisinde de sınır `max width=\linewidth, max totalheight=0.8\textheight` değeridir, yani yalnızca sığmayanlar küçülür.
Word çıktısı etkilenmez.

## Kaynak dosyalar

Kaynak depo: `/home/atilla/Projects/collaboration/KHO-YL-GA-Nobet`.
Filtre değişiklikleri `9d02976` ve `d1aa9db`, çıktı adı değişikliği `be190f6` commit'indedir.

| Dosya | Değişiklik |
|---|---|
| `article/filters/fit-tables.lua` | Yeni filtre |
| `article/_quarto.yml` | Filtre, `filters:` listesinin sonuna eklendi |
| `article/README.md` | Yazım notları ve "How it works" bölümüne açıklama eklendi |
| `article/tables/_table-related-works-tr.qmd`, `-en.qmd` | Etiket `{#tbl-related-works .longtable}` oldu |

## Şablonda yapılacaklar

1. `fit-tables.lua` dosyasını değiştirmeden şablonun `filters/` klasörüne kopyalayın.
2. `_quarto.yml` içindeki `filters:` listesinin sonuna `- filters/fit-tables.lua` ekleyin.
3. Bir sayfadan uzun, metin ağırlıklı tablolara `.longtable` sınıfını verin: `: Başlık {#tbl-ad .longtable}`.
   Bu sınıf olmadan uzun tablo tek sayfaya sığana kadar küçülür ve okunmaz hâle gelir.
4. `README.md` eklerini kaynak depodan alın (`git show 9d02976 -- article/README.md`).
5. Aşağıdaki kontrolleri yapın.

Şablonun klasör yapısı ve filtre listesi farklıysa yolları ona göre uyarlayın.

## Kullanım

- Tek bir tablonun sayfalara bölünmesi için: `.longtable`.
- Bütün belgede ya da tek bir profilde kapatmak için: `fit-tables: false` veya `fit-figures: false`.
  Bu ayarlar `_quarto.yml` ya da `_quarto-<profil>.yml` içine yazılır.

## Değiştirirken bozulmaması gerekenler

- **`\fittabular` ve dıştaki `tabular`:** `sn-jnl.cls` (Springer Nature) tabloları `threeparttable` içine alır ve bu paket `\tabular` komutunu değiştirir.
  `adjustbox` içinde doğrudan `tabular` kullanınca derleme `Missing \endgroup inserted` hatasıyla durdu.
  Bu yüzden dışta normal bir `tabular`, içte onun değiştirilmemiş kopyası olan `fittabular` vardır.
- **Hücreler Pandoc inline'ı olarak kalır:** Tabloyu `pandoc.write` ile tek parça LaTeX metnine çevirmeyin.
  Hücrelerdeki `[@key]` atıfları citeproc tarafından daha sonra işlenir.
- **Şekiller:** Quarto, ölçüsü verilmemiş görselleri `\pandocbounded` ile zaten sınırlar.
  Filtre, inç ölçüsüyle yazılan görseller (örneğin Mermaid `fig-width`) için gereklidir.

## Denenenler

Yerel sürümler: Quarto 1.8.21, TeX Live 2023.

- `default`, `elsevier`, `elsevier-crc`, `ieee`, `sage`, `springer-nature` ve `springer-svjour3` profilleri Türkçe ve İngilizce hatasız derlendi.
- Sayfa görünümü yalnızca Türkçe makalede, `default`, `elsevier` ve `springer-nature` profillerinde gözle kontrol edildi.
- 11 sütunlu bir deneme tablosu metin genişliğine küçüldü (filtrenin şekil desteği eklenmeden önceki sürümüyle).
- `fit-tables: false` ve `fit-figures: false` birlikte denendi; çıktı `longtable` ve sarmalanmamış görsellere döndü.

## Denenmeyenler ve sınırlar

- İki sütunlu düzenler (örneğin Elsevier `5p`, IEEE `journal`) ve alt şekiller denenmedi.
- Birleştirilmiş hücreli ya da alt bilgi satırlı tablolar bilerek değiştirilmez ve `longtable` kalır; bu yol denenmedi.
- GitHub Actions iş akışı Quarto 1.11.9 kullanır; filtre bu sürümle denenmedi.
- Filtre yalnızca `#tbl-` ve `#fig-` etiketli tablo ve şekillere uygulanır.
- Tablolar artık kayan nesnedir (float), bu yüzden LaTeX onları yazıldıkları yerden uzağa taşıyabilir.

## Filtreden bağımsız bir sorun: kırpık Mermaid şekli

Dört render aynı anda çalışırken bazı çıktılarda Mermaid'in ürettiği PNG'nin yarısı eksikti.
Aynı belge tek başına üç kez render edildiğinde şekil üçünde de tamdı.
Profilleri sırayla render edin ve göndermeden önce Mermaid şekillerine PDF'te bakın.

## Çıktı dosyası adı (`output-file`)

Çıktılar artık `article-tr.pdf` yerine `article-ga-nobet-tr.pdf` adıyla oluşur; İngilizce makale ve Word dosyaları da aynı kalıbı izler.
Kaynak dosyaların adı değişmedi, `quarto render article-tr.qmd` komutu aynı kalır.

| Dosya | Değişiklik |
|---|---|
| `article/article-tr.qmd`, `article-en.qmd` | Ön bilgiye `output-file: article-ga-nobet-tr` / `-en` eklendi |
| `article/scripts/bundle-submission.py` | `input_stem()` eklendi, `.tex` dosyası kaynak adıyla aranıyor |
| `article/README.md` | Çıktı dosyası adları güncellendi |

Şablonda yapılacaklar:

1. `bundle-submission.py` düzeltmesini alın (`git show be190f6 -- article/scripts/bundle-submission.py`).
   `output-file` ayarlanmamışsa betik eskisi gibi çıktı adını kullanır.
2. `ga-nobet` bu makaleye özeldir, şablona kopyalamayın.
   Şablonda `output-file` satırını yer tutucu bir adla ya da yorum satırı olarak ekleyin ve README'de anlatın.

Dikkat edilecekler:

- **Betik düzeltmesi zorunludur:** Quarto, `keep-tex` dosyasını `output-file` adıyla değil kaynak adıyla (`article-tr.tex`) yazar.
  Düzeltme olmadan render `article-ga-nobet-en.tex not found` hatasıyla durdu.
  Paketin içindeki `.tex` dosyası çıktı adını alır.
- **Ad `-<dil>` ile bitmelidir:** Betik, paket klasörünün adını son `-` işaretinden sonraki bölümden üretir (`submission-tr`).
- **Uzantı yazmayın:** Aynı ad hem PDF hem Word için kullanılır.
- **Ad `article-` ile başlamalıdır:** GitHub Actions iş akışı dosyaları `article-*.pdf` ve `article-*.docx` kalıbıyla toplar.
  Başka bir önek kullanılırsa `render.yml` de değişmelidir.
- Eski adlı dosyalar `_output/` içinde kalabilir.

`default`, `springer-nature` ve `docx` profilleri iki dilde tam render ile denendi; PDF, Word ve zip dosyaları doğru adlarla oluştu.
Diğer profiller bu değişiklikle denenmedi.

## Kontrol listesi

- [ ] Her profil, her dilde hatasız derleniyor (özellikle `springer-nature`).
- [ ] `.tex` dosyasında `.longtable` verilmeyen etiketli tablolar `fittabular` kullanıyor.
- [ ] PDF'te hiçbir tablo ya da şekil kenardan taşmıyor, kısa tablolar bölünmüyor.
- [ ] Tablo içindeki atıflar ve `@tbl-...` referansları doğru çıkıyor.
- [ ] Word çıktısı değişmedi.
- [ ] Çıktılar `output-file` adıyla oluşuyor ve gönderim zip'inde aynı adlı `.tex` ve PDF var.
- [ ] `output-file` satırı yokken de render ve paketleme çalışıyor (bu depoda `default` ve `springer-nature` profilleriyle denendi, çalıştı).
