# Yapay zeka araçlarını kullanma

**Makaleniz için yapay zeka araçlarını kullanabilirsiniz, ama bunu belirtmelisiniz ve her cümleden siz sorumlusunuz.**
Bu sayfa, kullanımın nasıl beyan edileceğini, neleri kontrol etmeniz gerektiğini ve araçların bu şablonun kurallarını nasıl öğrendiğini açıklar.

## İlk haftadan itibaren beyan edin

Çoğu dergi hangi yapay zeka araçlarını ne için kullandığınızı bilmek ister.
Şablonda bunun için `article/sections/_back-matter.qmd` dosyasında bir beyan vardır:

> During the preparation of this work the authors used [tool] in order to [reason].
> After using this tool, the authors reviewed and edited the content as needed and take full responsibility for the content of the published article.

`[tool]` yerine aracı, `[reason]` yerine ne için kullandığınızı yazın.
İlk haftada başlayın: bir aracı yeni bir iş için kullandığınızda hemen oraya ekleyin.
Sonda hatırlamazsınız.

**Örnek**: "... the authors used Claude in order to improve the English and debug the code, and ChatGPT in order to find search words."

Göndermeden önce [derginizin yapay zeka politikasını](journal-profiling.tr.md) kontrol edin: bazı dergiler başka bir metin veya başka bir yer ister.
Yapay zeka yönteminizin bir parçasıysa, örneğin verinizi etiketleyen bir dil modeli, onu Methods bölümünde de anlatın.

## Neler ters gidebilir

| Risk                         | Ne yapmalı                                                            |
|------------------------------|-----------------------------------------------------------------------|
| Uydurma kaynaklar            | Her makaleyi DOI'siyle kendiniz bulun, örneğin [JabRef](tools.tr.md) ile |
| Yanlış sayılar               | Her sayıyı kendi sonuçlarınızdan alın                                 |
| Açıklayamadığınız metin      | Kendi cümlelerinizle yeniden yazın veya silin                         |
| Başkalarından kopyalanmış metin | [İntihal](plagiarism.tr.md) kılavuzunu okuyun                      |
| Fazla güçlü iddialar         | Yalnızca sonuçlarınızın gösterdiğini söyleyin                         |
| Gizli veya kişisel veri      | Yüklemeyin                                                            |

### Bir makalenin PDF'ini yükleyebilir miyim?

- **Açık erişimli makale**: lisansı izin veriyorsa evet, örneğin CC BY.
- **Diğer makaleler**: hayır, çünkü yayıncının lisansı bunu yasaklayabilir.
  Araca yalnızca özeti verin.

## Bu şablonda yapay zeka araçları için kurallar

Bütün kurallar ana klasördeki tek bir dosyadadır: [AGENTS.md](https://github.com/ati-ozgur/article-template/blob/main/AGENTS.md) (İngilizce).
Örneğin: kaynak uydurma, sonuçları yalnızca `article/data/` klasöründen al, tahmin etmek yerine yazarlara sor.

Depoyu şu araçlardan biriyle açarsanız araç kuralları kendisi okur:

| Araç        | Okuduğu dosya      | Dosyada ne var                 |
|-------------|--------------------|--------------------------------|
| Codex       | `AGENTS.md`        | Kurallar                       |
| Claude Code | `CLAUDE.md`        | `AGENTS.md` dosyasını yükleyen tek satır |
| Gemini CLI  | `GEMINI.md`        | `AGENTS.md` dosyasını yükleyen tek satır |

- **Bir kuralı değiştirmek için** yalnızca `AGENTS.md` dosyasını düzenleyin.
- **Web sayfasındaki sohbette**, örneğin ChatGPT, Claude veya Gemini, araç bu dosyaları görmez.
  `AGENTS.md` metnini ilk mesajınıza kopyalayın.
- Yapay zeka araçları kurallara her zaman uymaz, bu yüzden her şeyi kendiniz kontrol edin.

### Neden sembolik bağlantı değil?

`CLAUDE.md` ve `GEMINI.md`, `AGENTS.md` dosyasına sembolik bağlantı (symbolic link) olabilirdi.
Bu, Linux ve Mac'te çalışır, ama Windows'ta Git böyle bir bağlantıyı çoğu zaman içinde yalnızca `AGENTS.md` adı yazan küçük bir metin dosyasına dönüştürür.
Araç o zaman kuralları okumaz ve siz bir uyarı görmezsiniz.
`@./AGENTS.md` satırı bütün sistemlerde çalışır.

Daha fazlası [Claude Code](https://code.claude.com/docs/en/memory) ve [Gemini CLI](https://github.com/google-gemini/gemini-cli/blob/main/docs/cli/gemini-md.md) belgelerinde.
