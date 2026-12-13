own notes:

kiihtyvyys ja askelmäärä suodatetusta datasta
kävelystä poistetaan kohina jotta askelhuiput voidaan tunnistaa. normaali kävelyn toistuvuus vastaa suodatettua
taajuusaluetta 0,7-3,0Hz. lasketaan kuinka monta askelta on havaittavissa suodatetusta kiihtyvyydestö
etitään paikalliset huiput, hyväksytään vain kynnystä ylittävät huiput, huippujen täytyy olla vähintään 0,3 sekuntin pääsä toisistaan. tulos tulee hyväksyttejen huippujen määrästä. 
-kävelyä vastaavat taajuudet säilytetään 


fourier
lasketaan askelmäärä kävelyn toistuvan taajuuden perusteella. lasketaan tehospektri, etsitään tehoalueelta voimakkain taajuus.
kerrotaan askeltaajuus mittausajan kestolla. fourier analyysi tunnistaa kuinka usein kävelyn kuvio toistuu

esim jos 2Hz taajuus tarkoittaa noin kahta toistuvaa askelta 1sekunnissa

kuljettu matka
lasketaan gps pisteiden muodostaman reitin kokonaispituus.
jokaisen peräkkäisen gps pisteiden leveys ja pituusaste muutetaan haverisinen kaavalla välimatkaksi.
pisteiden väliset matkat lasketaan metreinä. kaikki välimatkat summataan yhteen
haversinen kaava huomio maapallon kaarevuuden ja antaa ppythagoraan laskua paremman tuloksen leveys ja pituus asteella

keskinopeus
keskimääräinen nopeus koko mittausjakson aikana. nopeus on kuljettu matka jaettuna kuluneella ajalla.
tuloksena saadaan metriä sekunnissa. kerroin 3,6 muuntaa nopeuden kilometreiksi tunnissa
nopeus kertoo kuinka nopeasti mittauksessa on liikuttu

askelpituus
lasketaan yhden askeleen keskimääräinen pituus. askelpituus on kuljettu matka jaettuna otettujen askelten määrällä
mittaus yhdistää gpd datan reitinpituuden ja kiihtyysdatan askelmäärän.


halutut tulokset
-suodatetusta datasta askelmäärä
-fourier analyysin askelmäärä
-keskinopeus 
-kuljettu matka 
-keskimäärääinen askelpituus

visualisoidaan
-suodatettu kiihtyvyys signaali
-tehospektritiheys
-gps reitin kartalla