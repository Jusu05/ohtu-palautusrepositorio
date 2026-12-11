---
name: ui-testaus
description: 'Testaa sovelluksen web-käyttöliittymän selaimella. Käytä kun käyttöliittymää on muutettu tai kun pyydetään testaamaan käyttöliittymä.'
---
1. Käynnistä sovellus komennolla uv run src/web.py
2. sovellus käynistyy localhost:8000 
3. testaa playwright mcp avulla
4. testa seuraavat pelitilanteet
  - jokaisella pelimoudolla peli päättyy  3 voitolla     vähintää kahden erolla molemmille pelaajilla
5. listaa kaikki testit ja kerro mikä meni rikki, jos jotain meni rikki
