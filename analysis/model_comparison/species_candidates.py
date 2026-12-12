"""Manual species list for Bouhedma, mid-September (night + dawn recording).

Category D = documented at Bouhedma in a cited source (see results/reports/audit_2026-12-13.md, section 6.2).
Category R = regionally expected in the arid steppe of central Tunisia in September (resident, breeding
            or on autumn passage): an expectation, to be checked against Isenmann et al. 2005, not a record.
Category N = BirdNET's non-bird sound classes, kept so that noise (people, engines, dogs) is labelled
            instead of being forced onto a bird.
"""
D = """Aquila fasciata; Aquila chrysaetos; Falco biarmicus; Falco tinnunculus; Alectoris barbara; Coturnix coturnix;
Pterocles alchata; Athene noctua; Ramphocoris clotbey; Galerida cristata; Argya fulva; Turdoides fulva;
Curruca deserticola; Sylvia deserticola; Curruca melanocephala; Sylvia melanocephala; Curruca conspicillata;
Sylvia conspicillata; Phoenicurus moussieri; Sturnus unicolor; Passer hispaniolensis; Spilopelia senegalensis;
Streptopelia senegalensis; Struthio camelus; Numida meleagris"""
R = """Galerida theklae; Ammomanes deserti; Ammomanes cinctura; Alaemon alaudipes; Eremophila bilopha;
Alaudala rufescens; Calandrella rufescens; Calandrella brachydactyla; Melanocorypha calandra; Lullula arborea;
Oenanthe leucopyga; Oenanthe moesta; Oenanthe halophila; Oenanthe lugens; Oenanthe deserti; Oenanthe hispanica;
Oenanthe oenanthe; Oenanthe leucura; Cercotrichas galactotes; Monticola solitarius; Saxicola rubetra;
Phoenicurus phoenicurus; Phoenicurus ochruros; Luscinia megarhynchos; Muscicapa striata; Ficedula hypoleuca;
Lanius excubitor; Lanius meridionalis; Lanius senator; Pycnonotus barbatus; Emberiza sahari; Emberiza striolata;
Emberiza hortulana; Emberiza calandra; Bucanetes githagineus; Linaria cannabina; Serinus serinus; Chloris chloris;
Carduelis carduelis; Passer domesticus; Petronia petronia; Columba livia; Streptopelia turtur;
Streptopelia decaocto; Upupa epops; Merops apiaster; Merops persicus; Coracias garrulus; Cuculus canorus;
Caprimulgus ruficollis; Caprimulgus aegyptius; Caprimulgus europaeus; Burhinus oedicnemus; Cursorius cursor;
Pterocles orientalis; Pterocles senegallus; Tyto alba; Bubo bubo; Bubo ascalaphus; Otus scops; Asio otus;
Corvus corax; Corvus ruficollis; Apus apus; Apus pallidus; Ptyonoprogne rupestris; Hirundo rustica;
Delichon urbicum; Riparia riparia; Buteo rufinus; Falco peregrinus; Falco pelegrinoides; Falco naumanni;
Neophron percnopterus; Circaetus gallicus; Hieraaetus pennatus; Circus aeruginosus; Circus pygargus;
Phylloscopus trochilus; Phylloscopus collybita; Phylloscopus bonelli; Sylvia borin; Sylvia atricapilla;
Curruca communis; Sylvia communis; Curruca cantillans; Sylvia cantillans; Curruca iberiae; Curruca subalpina;
Curruca hortensis; Sylvia hortensis; Hippolais polyglotta; Iduna opaca; Iduna pallida; Acrocephalus scirpaceus;
Acrocephalus schoenobaenus; Acrocephalus arundinaceus; Cisticola juncidis; Scotocerca inquieta;
Motacilla flava; Motacilla alba; Anthus campestris; Anthus trivialis; Oriolus oriolus; Actitis hypoleucos;
Tringa ochropus; Charadrius dubius; Ardea cinerea; Nycticorax nycticorax; Bubulcus ibis; Ciconia ciconia"""
N = ["Human vocal", "Human non-vocal", "Human whistle", "Engine", "Dog", "Gun", "Siren", "Power tools", "Fireworks", "Noise"]

def names(block):
    return [s.strip() for s in block.replace("\n", " ").split(";") if s.strip()]
