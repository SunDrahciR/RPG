import streamlit as st
import json
import hashlib
from io import StringIO
from io import BytesIO

# ===============================
# DEFINIÇÕES DAS VIRTUDES
# ===============================

TEXTOS_VIRTUDES = {
    "Ardiloso": {"descricao": "Um caminho de golpes sujos, batalhas travadas na mente.", "efeito": "Dano e Resistência reduzidos pela metade; ganha 20 de Intelecto para cada 5 níveis e os Críticos são reduzidos em 1. Crítico só arranca membro caso seja 20 natural."},
    "Protetor": {"descricao": "A proteção de quem você se importa sempre vem a ser sua prioridade, sempre querendo acompanhá-los em situações de risco e tomando a frente do perigo.", "efeito": "Sua Resistência entra como Vida Temporária. Ela não se recupera por curas normais, mas ao fim da batalha se recupera ao máximo. Tem -2 de Velocidade para cada 2 níveis e ganha +2 de Resistência a cada 2 níveis."},
    "Brutal": {"descricao": "Você não se importa com mais nada durante a batalha, pois seu único objetivo é matar e destruir seus inimigos. Não para de bater até seus inimigos morrerem e, se tentarem fugir, fará de tudo para ir atrás.", "efeito": "+12 de Dano e +6 de Acerto para cada 10 níveis. Não possui ações de esquiva."},
    "Sagacidade": {"descricao": "Aquele que pensa antes de agir, tomando decisões rápidas e certeiras, com alta desconfiança de todos, e incapaz de tomar atitudes de colocar sua vida em risco rapidamente.", "efeito": "Para cada 25 de Velocidade, ganha +15 de Intelecto e -7 de Dano."},
    "Honrado": {"descricao": "Você não é capaz de quebrar seus ideais do que é o certo; não pode atacar alguém que esteja com enfermidade causada por outra pessoa.", "efeito": "Vontade atual vai para Dano e Resistência. Em testes de Vontade para fazer algo contra sua honra, o teste aumenta em 5 para cada 2 níveis."},
    "Duelista": {"descricao": "Você se enxerga como o único capaz de carregar o peso da batalha, evitando que seus aliados entrem em combate o máximo possível.", "efeito": "Ao escolher um alvo, ambos entram em Duelo Justo, recebendo +15 em Acerto e Dano um contra o outro para cada 5 níveis seus. Se um dos duelistas atacar ou for atacado por um terceiro, ambos ficam com desvantagem nas rolagens."},
    "Determinação": {"descricao": "Uma mentalidade baseada em persistência, resistência e força. Quanto mais difícil fica a batalha, mais o personagem se recusa a desistir.", "efeito": "Ganha +5 de Resistência e Dano a cada 25 de Vida perdida. Ao escolher um inimigo como alvo, deve continuar tentando enfrentá-lo; se abandonar voluntariamente o confronto para atacar outro alvo, sofre 2 desvantagens em todas as rolagens por 2 turnos."},
    "Egocêntrico": {"descricao": "Você se enxerga como poderoso em batalha, não obedecendo ou dando importância para quem é mais fraco.", "efeito": "Após receber 3 golpes com sucesso, ganha 1 dado a mais (uma vez). Quando tem mais atributo que o oponente, ganha um d4 a mais no resultado do dado em rolagens desse atributo."},
    "Pacifista": {"descricao": "Não é capaz de matar e tenta impedir que assim o façam, pois toda a vida é sagrada.", "efeito": "Só consegue contra-atacar. Contra-ataques são uma ação garantida com dobro de dano. O mínimo de Vida que o oponente pode ficar é 1 ponto e não arrancam membros."},
    "Coletivista": {"descricao": "Lutar é um fardo grande demais para se fazer sozinho; sempre tente apoiar seus aliados em qualquer decisão.", "efeito": "Para cada aliado, aumente seus bônus em 20 pontos e seus aliados ganham 10 de Vontade para cada outro aliado em campo. Sozinho, sua Resistência cai pela metade."},
    "Impulsividade": {"descricao": "Sempre age antes de pensar, pois pensar muito é pra nerds.", "efeito": "Para cada 25 de Velocidade ganha +15 de Dano e perde 5 de Intelecto. Caso zere o Intelecto, diminua diretamente o Acerto."},
    "Colosso": {"descricao": "Um gigante talvez não em estatura, mas na capacidade de aguentar danos e continuar de pé; as dores da batalha só servem de incentivo para continuar lutando.", "efeito": "Para cada 50 de dano tomado, ganha +15 de Defesa. Os ganhos de Defesa são diminuídos da Velocidade."},
    "Persistente": {"descricao": "Aquele que, mesmo em situações conturbadas, ainda tenta; e, se falha, tenta novamente.", "efeito": "Toda vez que tirar fracasso no dado, ganha 1 acúmulo. Cada acúmulo equivale a +15 de Resistência e Acerto. Máximo de 6 acúmulos; pode gastar qualquer quantidade a qualquer momento."},
    "Redentor": {"descricao": "A virtude daqueles que fariam de tudo por aqueles a quem se importam, custando o que custar.", "efeito": "Esta Virtude causa só metade do dano. Ao gastar sua ação tática acolhendo, confortando ou realizando ações similares, concede Vida Temporária. Não pode conceder novamente até que a Vida Temporária se zere."},
    "Cativante": {"descricao": "A alma da festa, aquele que sabe o que dizer para motivar aliados e enlouquecer inimigos, com presença impossível de ignorar que preenche o coração de seus aliados.", "efeito": "Ao longo da batalha, sempre que tirar +15 no dado, seus aliados ganham +15 de Vontade. Esse ganho é Motivação, um valor acumulativo que dura a batalha. Cativantes levam o dobro de dano."},
}

# Nomes antigos usados em versões anteriores da ficha.
ALIASES_VIRTUDES = {
    "Brutalidade": "Brutal", "Honra": "Honrado", "Ego": "Egocêntrico", "Pacifismo": "Pacifista"
}

# Catálogo de Haki: as escolhas são separadas por Virtude e trilha.
# Cada entrada contém o texto de regra correspondente ao Livro de Regras 1.4.0.
HAKI_CATALOGO = {
"Ardiloso": {
"armamento": ["Golpes furtivos dão 2d12 a mais por grau do Haki do Armamento.", "Dano de Haki do Armamento não é diminuído.", "Crítico com Haki do Armamento dá Fraqueza grau 1 por 2 rodadas.", "Ao acertar crítico, ganhe +15 em Haki do Armamento.", "Críticos com Haki do Armamento têm dano 3x maior."],
"visao": ["Ao acertar golpe furtivo, seu Haki da Visão aumenta em 10.", "Com Haki da Visão maior que o alvo, golpes furtivos não são percebidos por passivas de Haki.", "Para cada grau de Haki da Visão, +25 de dano em golpes furtivos.", "A cada 2 graus de Haki da Visão, diminua o crítico em 1.", "Por rodada furtivo, +25 de Haki da Visão; a cada 5 rodadas, diminua o crítico em 1. Bônus descartados ao sair do furtivo."],
"rei": ["Ao ativar Haki do Rei, fique Furtivo Mestre por 2 rodadas (3 usos por arco); não é detectado por Haki da Visão e dano de Haki do Armamento não é diminuído.", "Ao ativar Haki do Rei e atacar, não aplique a redução da Virtude nesse golpe.", "Ao entrar em modo furtivo, seja Furtivo Mestre por turnos iguais ao grau do Haki do Rei; restaura ao fim da batalha.", "Ganhe +30 de bônus de Haki do Rei por turno furtivo.", "O crítico diminui em 1 por ativação do Haki do Rei (intervalo de 5 rodadas)."]},
"Protetor": {"armamento": ["Sangramento e Veneno têm o dano diminuído pelo grau do Haki do Armamento x10 no turno.", "Em ações defensivas, Haki do Armamento aumenta em x1d3.", "Ao defender um aliado, diminua o dano recebido em 25 x grau do Haki do Armamento.", "Toda vez que for acertado, ganhe 10 de Resistência x grau do Haki do Armamento (duração do arco).", "Ganhe 200 de HP x grau do Haki do Armamento."], "visao": ["Ao entrar na frente de golpe que acertaria um aliado, ganhe mais 1 dado a cada 2 graus de Haki da Visão.", "Para bloqueios, some Haki da Visão para diminuir danos.", "Para cada dado rolado em ação defensiva, ganhe +10 de Haki da Visão.", "A cada 25 pontos de evolução do Haki da Visão, ganhe +2d6x5 de Resistência.", "Role o dobro de dados em uma ação defensiva."], "rei": ["Some Haki do Rei em Resistência por ativação (limite de 3 ativações).", "Resistência soma dobrada em Vontade ao usar Haki defensivamente.", "Cure 1/4 da Vida total ao ativar Haki do Rei (4 usos por batalha).", "Dobre sua Resistência ao defender com Haki do Rei.", "Ignore efeitos e tipos de golpes ao bloquear com Haki do Rei."]},
"Brutal": {"armamento": ["Adicione Haki do Armamento no dano de Sangramento.", "Adicione o dano de Sangramento inimigo em seu Haki do Armamento, sem incluir o dano da habilidade anterior.", "Ganhe grau de Sangramento inimigo x10 em Haki do Armamento.", "Alvos sangrando perdem a Ação Tática.", "Ao acertar golpe com Haki do Armamento, o Sangramento atual causa dano novamente e aumenta o grau em 1."], "visao": ["Adicione metade do seu Haki da Visão ao dano.", "A cada grau de Haki da Visão, golpes Multi-Hit dão um dado respectivo a mais.", "Ao acertar Multi-Hit, ganhe dados rolados x10 em Haki da Visão durante a batalha.", "O valor para dar contra-ataques diminui em 1 por grau de Haki da Visão.", "Multiplique a quantidade de dados rolados em Multi-Hit por cada grau do Haki da Visão."], "rei": ["Ao usar Haki do Rei, dê o dano de Sangramento atual 2 vezes a quem estiver sangrando.", "Multiplique por 2 a quantidade de dados em Multi-Hit durante o uso do Haki do Rei.", "Aumente o Sangramento inimigo para grau 3 ao usar Haki do Rei.", "Multi-Hit muda de d20 para d20+d12 durante uso do Haki do Rei.", "Os efeitos positivos do dado dobram ao usar Haki do Rei."]},
"Sagacidade": {"armamento": ["Adicione Intelecto ao dano no Haki do Armamento.", "Em golpes com Haki do Armamento, diminua o crítico em 1.", "Teste de Intelecto contra defesa inimiga; ao passar, ganhe +20 em Haki do Armamento.", "A cada 25 de Haki do Armamento além do bônus do grau, ganhe +25 de Intelecto.", "Perca o debuff da Virtude em golpes 15+ com Haki do Armamento."], "visao": ["Esquivas ganham 1 dado a mais para cada 75 de Haki da Visão além do bônus do grau.", "Para todo acerto que fizer, ganhe +10 em Haki da Visão.", "Adicione Intelecto como atributo extra para cálculo de Haki da Visão.", "Role 1d2 no começo do turno; para cada 2 graus de Haki da Visão, aumente o resultado em +1 e multiplique o acerto de um golpe por ele (intervalo de 3 rodadas).", "Ao usar Haki da Visão, ele aumenta equivalente ao seu nível (uma vez a cada 3 rodadas)."], "rei": ["Ao usar Haki do Rei, ganhe +30 de Intelecto (3 usos por batalha).", "Ganhe +15 de Intelecto por condição negativa perdida ao usar Haki do Rei.", "Adicione Intelecto x2 em Haki do Rei.", "O bônus de Haki do Rei dura um turno a mais para cada 70 de Intelecto.", "Ao usar Haki do Rei, dê seu Intelecto em dano direto e cause Fadigado por 1 turno a mais em quem não resistir."]},
"Honrado": {"armamento": ["Toda vez que tirar 15+ no dado, receba +2 em Haki do Armamento.", "Para cada 25 de Haki do Armamento, ganhe +5 de Resistência e Dano.", "Todo ponto de Vontade ganho é dobrado se tiver levado dano de oponente que tirou 15+.", "Role 1d4x10 de Vontade para cada grau de Haki do Armamento no começo da batalha.", "Adicione Vontade x1d grau de Haki do Armamento em teste de bloqueio."], "visao": ["Para cada 30 de Haki da Visão, ganhe +5 de Vontade.", "Ao tirar 15+ em teste com Haki da Visão, ganhe +20 de Vontade.", "Sempre que for acertado, ganhe 1d4x2 de Haki da Visão (duração do arco).", "Para cada 2 graus de Haki da Visão, ganhe 1d8x10 de Vontade no começo da batalha.", "Para cada 50 de Haki da Visão, ganhe uma rerrolagem de teste."], "rei": ["Ao ativar Haki do Rei, ganhe +25 de Vontade por grau do Haki (uma vez por batalha).", "Ao usar Haki do Rei, ganhe +20 de Vontade por condição de status da qual se livrar.", "Ganhe +25 de Haki do Rei a cada uso consecutivo (máximo 5 usos).", "Ganhe +20 de Dano e Resistência por cada 15+ em dados usando Haki do Rei.", "Ao ativar Haki do Rei, cause 25 de dano na Vida direta do inimigo por cada 50 de Vontade."]},
"Duelista": {"armamento": ["Ganhe 2d4 de Haki do Armamento a mais para cada 10 de Haki do Armamento que seu oponente tiver a mais que você.", "Uma vez a cada 2 rodadas, ganhe +25 em Haki do Armamento; zera quando não atacar o mesmo alvo.", "Ryou ativa com 16 no dado.", "Ao ser acertado, adicione seu Haki do Armamento x2 em Resistência.", "Seu oponente não ganha bônus de suas habilidades (uma batalha escolhida por arco)."], "visao": ["Para cada inimigo na batalha, seu Haki da Visão aumenta em 25.", "Sempre que esquivar, seu próximo ataque ganha 3d6 a mais em Haki da Visão.", "Adicione seu Haki da Visão no cálculo de dano.", "Se seu Haki da Visão for 50 pontos maior que o do oponente, ganhe +1d20.", "Poderá selecionar até dois inimigos sem receber nenhum tipo de debuff."], "rei": ["Ao usar Haki do Rei, ganhe os bônus de sua habilidade sem passá-la ao inimigo por 2 rodadas (intervalo de 3 rodadas após o efeito passar).", "Ao usar Haki do Rei contra alguém com grau menor, ganhe a diferença entre os Hakis em dano no próximo golpe.", "Ao acertar golpe com Haki do Rei, o alvo fica com Fraqueza grau 2 pela próxima rodada (intervalo de 4 rodadas).", "Haki do Rei fica x2 contra um alvo (uma vez por arco).", "Ao usar Haki do Rei, ganhe +100 de Vontade por inimigo derrotado neste arco (uma vez por batalha)."]},
"Determinação": {"armamento": ["Para cada 45 de Haki do Armamento natural, ganhe +1d20x10 de Vida.", "Após ser acertado, teste Haki do Armamento e ignore essa quantidade do dano recebido.", "Ao acertar golpe com Haki do Armamento, dê sua Vontade dobrada de dano, ignorando Resistência se tirar 18+.", "Se acertar crítico, adicione sua Resistência com Haki do Armamento ao dano.", "Adicione uma quantidade escolhida de Vida aos danos de Haki do Armamento durante uma batalha; perca essa quantidade de Vida escolhida."], "visao": ["A quantia de Intelecto em Haki da Visão é 1,5x maior.", "Adicione seu nível x5 em Haki da Visão.", "Para cada 30 de Haki da Visão, ganhe +4d6 de Dano.", "Em sucesso ou crítico, o próximo dado pode ser rerrolado uma vez por grau de Haki da Visão.", "Ao escolher um alvo, pelo resto do arco, seu Haki da Visão aumenta em 3x em ações contra ele."], "rei": ["Ao entrar em Morrendo, deixe todos os inimigos em campo com Fadigado por 2 turnos.", "Teste Vontade + Haki do Rei; cure o resultado em Vida (gasta um uso do Haki do Rei).", "Ao usar Haki do Rei, passe todas as condições de status que te afligem para algum inimigo.", "Ao usar habilidade com Haki do Rei, seu oponente não poderá negá-la.", "Ao entrar em Morrendo, gaste Haki do Rei para voltar à Vida cheia; cada uso reduz sua Vida máxima em 30 pontos."]},
"Egocêntrico": {"armamento": ["Se seu Haki do Armamento for maior que o do inimigo, ganhe +20 de Haki do Armamento.", "Se seu grau de Haki do Armamento for maior, ganhe +30 por grau de diferença.", "Se empatar, a cada 3 rodadas teste; ao passar, o Haki inimigo é considerado um grau menor contra você.", "Some seu nível x10 ao bônus de Haki do Armamento.", "A cada 2 graus de Haki do Armamento, ganhe 1d20 a mais."], "visao": ["Para cada 20 pontos a mais que o oponente em Haki da Visão, ganhe 2d6 a mais de Haki da Visão.", "Para cada grau de Haki da Visão a mais por pessoas em campo, ganhe +10 de Haki da Visão.", "Ao acertar dado 18+, cause Fraqueza grau 2 por 1 turno; aumenta 1 turno a cada 50 de Haki da Visão.", "Ganhe 1d20 a mais para cada 2 graus de Haki da Visão.", "Para cada dado a mais que tiver, ganhe 50 de Haki da Visão."], "rei": ["Se seu Haki do Rei for maior que o do oponente, ganhe +20 em seus atributos.", "Ao usar Haki do Rei contra inimigo, divida seu Haki do Rei por cada atributo e subtraia esse valor dos atributos do oponente.", "Ao usar Haki do Rei, escolha um atributo; considere-o 1 ponto maior que o atributo respectivo do oponente.", "Se oponente tiver Haki do Rei maior, em Disputa de Haki considere o valor do dado para definir o ganhador.", "Ao acertar golpe com Haki do Rei, escolha Fraqueza 3 por 2 rodadas ou Fadigado por 1 rodada (intervalo de 3 rodadas)."]},
"Pacifista": {"armamento": ["Ao ser acertado, pode bloquear com Haki do Armamento; para cada 50 de dano recebido, cure 1d20 de Vida.", "Para cada 25 de dano que alguém levaria, ganhe +1 de Haki do Armamento.", "Para se defender de golpes mentais, seu Haki é dobrado.", "Ao usar Haki do Armamento, seu dano é considerado Mental.", "Role 2d8; se tirar 1 ou 8 em um deles, poderá atacar neste turno."], "visao": ["Ao contra-atacar, role 1d4; se tirar par, seu Haki da Visão aumenta em 1,5x durante o contra-ataque.", "Ao esquivar, role 1 dado a mais para cada grau de Haki da Visão.", "Diminua o crítico em 1 para cada grau de Haki da Visão.", "Ao esquivar, role 1d6x10 e ganhe esse valor em Haki da Visão (intervalo de 3 rodadas).", "Ao acertar inimigo com dano crítico, esse dano aumenta em 2x."], "rei": ["Ao usar Haki do Rei, poderá atacar neste e no próximo turno.", "Ao contra-atacar com Haki do Rei, o bônus de Haki do Rei é x2.", "Ao usar Haki do Rei, seu efeito é estendido por mais um turno.", "Ao ativar Haki do Rei, libere aliados de condições de status atuais ou novas por 3 turnos (intervalo de 3 turnos após passar).", "Ao usar Haki do Rei, sua Vontade aumenta em x3 (1 uso a cada 5 rodadas)."]},
"Coletivista": {"armamento": ["Ganhe +10 de Haki do Armamento por aliado.", "Toda vez que um aliado levar dano, ganhe 2d6 de Haki do Armamento.", "Durante ação em conjunto, seu Haki do Armamento aumenta em 25 por aliado.", "Impact ganha x1d da quantidade de aliados em dano.", "Todo turno de aliado numa batalha dá +10 de Haki do Armamento."], "visao": ["Ganhe +10 de Haki da Visão por aliado.", "Compartilhe metade do seu Haki da Visão com aliados.", "Ao esquivar, ganhe +20 de Haki da Visão por aliado (bônus reseta ao ser acertado).", "Para cada grau de Haki da Visão aliado, ganhe +20 de Haki da Visão.", "Todos os aliados ganham +25 de Haki da Visão por grau do seu Haki da Visão."], "rei": ["Ao ativar Haki do Rei, dê +10 por grau de Haki do Rei para aliados.", "Ao usar Haki do Rei, ganhe +25 de Haki do Rei por aliado.", "Ao ativar Haki do Rei, seus aliados são livres de 2 condições de status.", "Ao ativar Haki do Rei, aliados não recebem dano de fontes passivas pelo resto do turno (intervalo de 2 rodadas).", "Dê o bônus de seu Haki do Rei para seus aliados na próxima ação (intervalo de 5 rodadas)."]},
"Impulsividade": {"armamento": ["Golpes com Haki do Armamento dão +1d4x5 de dano para cada 30 de Velocidade.", "Some Velocidade como atributo extra para Haki do Armamento.", "Ao acertar sucesso em golpe com Haki do Armamento, ganhe 1d4x10 de Velocidade.", "Some o último Teste de Deslocamento x2 em Haki do Armamento a cada 3 rodadas.", "Ganhe a quantidade de Vida perdida como Velocidade, limitada ao Haki do Armamento atual."], "visao": ["Toda Ação de Deslocamento ganha 1d6 de Haki da Observação por batalha.", "Ao usar Haki da Observação, ganhe 1d6x10 (limite: grau do Haki da Observação).", "Ao esquivar de ataque, ganhe mais uma Ação de Deslocamento no próximo turno.", "Ao falhar em teste, rerrole com 1 dado a mais por grau de Haki da Visão; um uso por grau.", "Para cada Ação de Deslocamento, ganhe +15 de Haki da Visão (duração do arco)."], "rei": ["Ao usar Haki do Rei, seu Deslocamento é dobrado neste turno.", "Ao usar Haki do Rei, some Velocidade no bônus.", "Ao usar Haki do Rei, Velocidade vai para Força, M.A. e Elemento.", "Condições negativas removidas ao ativar Haki do Rei concedem +45 de Velocidade por condição.", "Adicione seu Deslocamento das 3 últimas rodadas em Haki do Rei (cooldown de 2 rodadas; não acumula)."]},
"Colosso": {"armamento": ["Para cada 2 graus de Haki do Armamento, ganhe +1 dado em ações de bloqueio.", "Some Defesa natural como atributo extra de Haki do Armamento.", "Se levar dano no valor do seu Haki do Armamento, ganhe +50 de Haki do Armamento.", "Some o último teste de bloqueio no próximo bloqueio (intervalo de 3 rodadas).", "Para cada 2 graus de Haki do Armamento, ganhe 100 de Defesa."], "visao": ["Tenha +20 de dano por grau de Haki da Visão.", "Ao tirar crítico, ganhe o bônus do segundo Haki da Visão sem considerar Vontade em dano no próximo turno.", "Para cada 200 de dano causado, ganhe +25 de Haki da Visão.", "Para cada 200 de dano recebido, ganhe +25 de Haki da Visão.", "Seu bônus de Haki da Visão é somado em dano."], "rei": ["Ao usar Haki do Rei, ganhe +100 de dano e Defesa durante o próximo turno.", "Ao usar Haki do Rei, sua Defesa é diminuída da próxima rolagem inimiga (intervalo de 3 rodadas).", "Ao usar Haki do Rei, Defesa é somada ao seu maior atributo entre Força, Elemento e M.A.", "Condições negativas removidas ao ativar Haki do Rei recuperam 50 de Vida por condição.", "Sua Defesa não pode ser ignorada por danos (um uso por grau do Haki do Rei)."]},
"Persistente": {"armamento": ["Ao tirar sucesso em teste de bloqueio com Haki do Armamento, role 1d2; se tirar 2, ganhe 2 acúmulos.", "Seu grau de Haki do Armamento é ganho em acúmulos ao levar dano crítico.", "Some seu grau de Haki do Armamento +10 ao valor dos acúmulos.", "Uma vez por batalha, ganhe a quantidade de falhas tiradas no combate como acúmulos.", "O valor dos acúmulos é dobrado."], "visao": ["O limite de acúmulos aumenta em 1 para cada grau de Haki da Visão.", "Ao tirar falha crítica, aumente o limite de acúmulos em 2.", "Não gaste um acúmulo por nível de Haki da Visão por batalha.", "Ganhe +10 no valor dos acúmulos por falha no dado.", "Se aumentar o limite de acúmulos, ganhe +2 adicionais."], "rei": ["Uma vez por batalha, ao ativar Haki do Rei, ganhe o limite de acúmulos.", "Ao falhar em rolagem de ação com Haki do Rei, pode gastar todos os acúmulos; valor dobrado e rolagem considerada crítica (mínimo 10 acúmulos).", "Ao usar Haki do Rei, ganhe +2 no limite de acúmulos se tirar falha.", "Para cada condição negativa removida com Haki do Rei, ganhe +2 acúmulos.", "O valor dos acúmulos é dobrado ao usar Haki do Rei e ganhe 2 acúmulos."]},
"Redentor": {"armamento": ["Cure seu grau de Haki do Armamento x10 da Vida Temporária criada por você, uma vez por Vida Temporária.", "Suas Vidas Temporárias se curam 1d (seu grau de Haki) x5 ao final de todo turno.", "Quando seu escudo for quebrado, o atacante recebe sua Vontade como Dano de Haki direto.", "Se levar dano, pode fazer um aliado perder o escudo para você ganhá-lo; o aliado perde a Vida do escudo da Vida direta dele.", "Some seu Haki do Armamento (sem Vontade) x3 para criação de Vidas Temporárias."], "visao": ["Cure o grau do Haki da Visão x10 da Vida Temporária de um aliado por rodada.", "Quando escudo de Vida gerado por você for zerado, teste Haki da Visão (DT grau x50); se passar, fica com 25 pontos em vez de zerar.", "Danos de condição não causam dano na Vida Temporária dada por você.", "Se fizer ação completa para criar escudo de Vida Temporária, some o bônus (sem Vontade) do Haki da Visão à Vida do escudo.", "Escudos criados por você têm +1,5x a cada 2 graus do seu Haki."], "rei": ["Poderá somar o bônus de Haki do Rei para Vidas Temporárias.", "Se fizer Vida Temporária usando Haki do Rei, ganhará o dobro de Vida.", "Ao usar Haki do Rei, cure completamente uma Vida Temporária criada por você.", "Ao usar Haki do Rei, dobre a Vida de uma Vida Temporária criada por você.", "Una todas as Vidas Temporárias em uma para si; danos dados a aliados passam a ir para você, mesmo se o escudo cair (um uso por batalha)."]},
"Cativante": {"armamento": ["Ao usar Haki do Armamento em crítico, dê Confusão por 2 turnos.", "Seu grau de Haki do Armamento no começo da batalha é dado como quantidade de turnos que seu inimigo fica com Fraqueza.", "Some seu grau de Haki do Armamento +5 no valor das Motivações.", "Uma vez a cada 5 turnos, dê a quantidade de acúmulos x5 no atributo mais alto do aliado.", "O valor das Motivações é dobrado."], "visao": ["Se inimigo estiver com Confusão, teste Haki da Visão (DT grau x50); se passar, a Confusão rola 2 dados a mais e escolha o efeito.", "Toda Fraqueza causada pode durar 1 turno para cada 2 graus de Haki da Visão, em vez do original.", "Condições de Fraqueza ou Confusão causadas por você serão um grau maior se tiver mais Haki da Visão que o oponente.", "Sempre que esquivar, conceda 2 níveis de Motivação a aliados.", "Se seu Haki da Visão for um grau maior que o oponente, ele rola com desvantagem."], "rei": ["Ao usar Haki do Rei, conceda 3 níveis de Motivação para aliados.", "Se tirar sucesso no uso de Haki do Rei, o valor das Motivações aumenta em 5.", "Usos do Haki do Rei rolam com 2 dados a mais.", "Falhar em rolagens com Haki do Rei concede 3 níveis de Motivação.", "Se aliados tiverem pelo menos 15 níveis de Motivação ao usar Haki do Rei, também ganham seu bônus na próxima ação; zere os níveis de Motivação."]}
}

# Catálogo de habilidades próprias das Virtudes (sem Faixas e sem Haki).
# Nomes, efeitos e referências de arco foram transcritos do Livro de Regras 1.4.0.
# Cada opção é selecionada pelo jogador e salva pelo identificador do catálogo.
VIRTUDE_HABILIDADES_CATALOGO = {
    "Ardiloso": [
        ("Golpe Oportuno", "Caso o oponente tire 5 ou menos no dado, poderá rolar 1d20; se tirar 15+, pode fazer um ataque de oportunidade. (Arco Curto)"),
        ("Golpe Secreto", "Ao realizar um ataque furtivo, causará Sangramento. Caso o golpe já causasse Sangramento, aumenta o Grau causado em +1. (Arco Curto)"),
        ("Golpe Malandro", "Para cada Grau da Arma do oponente, ganha +25 de Dano. (Arco Curto)"),
        ("Saquear", "Role um Teste de Velocidade contra o Teste de Força ou M.A. do oponente. Caso passe, roube um Arsenal dele. (Arco Curto)"),
        ("Movimentação Secreta", "Pode fazer um Teste de Velocidade (DT definida pelo mestre). Se passar, seus golpes serão furtivos durante os próximos 2 turnos. (Arco Grande)"),
        ("Golpe Obscuro", "Caso o alvo esteja sangrando, dobra o dano do Sangramento. (Arco Grande)"),
        ("Tocar na Ferida", "Caso o alvo esteja sangrando, o Crítico é 2,5x maior. (Arco Grande)"),
        ("Mestre Furtivo", "Seus inimigos precisam rolar um Teste de Haki da Observação + Intelecto (DT = seu Haki da Observação + Intelecto e Velocidade). Caso falhem, todos os seus golpes são furtivos, ignorando Previsão, até o próximo turno. (Arco de Incidente)"),
        ("Leitura de Campo", "Durante esses dois turnos, o crítico é 1 menor e o dano do crítico é 2,5x. (Arco de Desastre)"),
        ("Perversidade Final", "No terceiro crítico seguido, dá 3x de Dano e arranca olho garantidamente. (Arco de Desastre)"),
        ("Destreza Cabal", "Caso tenha acertado um Ataque Furtivo ou crítico, não terá nenhum Debuff no próximo ataque. (Arco de Desastre)"),
    ],
    "Protetor": [
        ("Abalo Compensado", "Em rolagens de 15 a 19 para bloqueios, considere 1,7x ao invés de 1,5x. (Arco Curto)"),
        ("Golpe Secreto", "Role um teste de Intelecto. Caso passe, o próximo golpe do oponente rolará 2d4. Caso tire 2 em um deles, o ataque virá para você. (Arco Curto)"),
        ("Defesa Imunológica", "Ao estar afligido por alguma condição de status, uma vez por turno, poderá rolar 2d6. Caso tire 6 em um deles, diminua em um grau a condição de status. (Arco Curto)"),
        ("Assumir Danos", "4 e 5 em testes de bloqueio são neutros; 14 e 13 dão +2 em Resistência para cada nível. (Arco Curto)"),
        ("Corpo Blindado", "Role +2d20 em testes de Resistência. (Arco Grande)"),
        ("Homem de Aço", "Gaste a Ação Padrão e adquira Resistência de Aço por 3 turnos. (Arco Grande)"),
        ("Resiliência Total", "Diferente do efeito original, caso esteja na margem de Estado de Lesão, transforme a Penalidade em bônus para ações defensivas. (Arco de Incidente)"),
        ("Redirecionamento Elemental", "Diferente do efeito original, ao invés de somente ignorar os 40%, recupere a quantia ao escudo natural da sua Virtude. (Arco de Incidente)"),
        ("Prensa Corporal", "Role golpes não nomeados considerando Resistência para dar dano. (Arco de Incidente)"),
        ("Escudo Sangue-Suga", "Ao ser acertado por um golpe e escolhendo bloqueio como reação, role 2d8. Caso tire 1 ou 8 em um deles, recupere 40% do dano de Vida (não considerando diminuições). (Arco de Incidente)"),
        ("Defesa Mestre", "Ao usar sacrifício, poderá rolar um bloqueio (2 vezes por rodada). (Arco de Desastre)"),
        ("Protetor Absoluto", "Anule 1 ataque por completo. (Intervalo de 5 turnos). (Arco de Desastre)"),
    ],
    "Brutal": [
        ("Ataque Sanguinário", "Seus golpes dão Sangramento grau 1; o dano de seu Sangramento leva em conta mais um dado. (Arco Curto)"),
        ("Berserk", "Ao estar com Sangramento infligido pelo inimigo, recebe este dano como bônus em seus próprios danos. (Arco Curto)"),
        ("Emoção no Combate", "Ao tirar 17+ em um golpe, o alvo fica 1 turno com Fraqueza grau 1 e você ganha +10 de Dano a cada 5 níveis. (Arco Grande)"),
        ("Fúria de Batalha", "Para cada grau de Sangramento inimigo em campo, dê +15 de Dano. (Arco Grande)"),
        ("Ataques de Ira", "Para cada golpe dado em Multi-Hit, dê +5 de Dano e Acerto. (Arco Grande)"),
        ("Prazer no Sangue", "Pegue o maior dano de Sangramento infligido a um inimigo e converta-o em dano para seus golpes. (Arco de Incidente)"),
        ("Combo de Morte", "Para cada hit em golpes Multi-Hit acertado, aumente em +5 os danos de Sangramento em seu alvo. (Arco de Incidente)"),
        ("Dá que eu te dou outra", "Ao ser alvo de um ataque, role 1d2. Caso tire 2, ganha +25 de Acerto e Dano em um contra-ataque para cada 10 níveis. (Arco de Desastre)"),
        ("Presa Abatida", "Escolha um oponente em campo; para cada Grau de Sangramento que este oponente estiver, ganha +50 de Dano. (Arco de Desastre)"),
    ],
    "Sagacidade": [
        ("Mente Afiada", "Faça um teste de Intelecto (DT seu nível x25); ganha +20 a cada 10 níveis de Velocidade durante 2 turnos. (Arco Curto)"),
        ("Plano Tático", "Gaste a Ação Padrão deste turno e, no próximo, todos os aliados ganham mais 1/4 do seu Intelecto de Acerto e, em ações em conjunto, ganham metade do Intelecto. (Arco Curto)"),
        ("Ataque Rápido", "Caso faça uma esquiva cuja Velocidade seja 50 pontos maior que o Acerto inimigo, ganhe 25 de Velocidade nos próximos dois turnos (uma vez por batalha ou ao acertar um crítico). (Arco Curto)"),
        ("Mach 3", "Ao acertar três golpes seguidos, ganhe +25 de Velocidade por 3 turnos (a cada 5 níveis, este bônus aumenta em 15). (Arco Curto)"),
        ("Movimentação Relâmpago", "Ao se mover para trás do alvo, ganhe +10 em Intelecto a cada 5 níveis no próximo golpe. (Arco Grande)"),
        ("Mente Técnica", "Role 1 dado por quantidade de pessoas. Para cada 1 no dado, ganhe +20 de Intelecto. (Arco Grande)"),
        ("Estudo de Cenário", "Role 2 dados por quantidade de turnos. Ganhe 8 de Velocidade para cada número tirado. (Arco de Incidente)"),
        ("Acrobático", "Role um teste de Velocidade; ele será somado no seu Intelecto do próximo golpe. (Arco de Incidente)"),
        ("Estrategista Nato", "Para cada aliado em campo, ganhe +20 de Intelecto. Em ações em conjunto, ganhe +25 em Acerto e Dano para cada 10 níveis, somando os níveis dos envolvidos. (Arco de Desastre)"),
        ("Esquiva em Sombra", "A cada 5 turnos, ganhe 1 esquiva garantida. (Arco de Desastre)"),
    ],
    "Honrado": [
        ("Batalha Moral", "3 vezes por batalha, pode fazer um Teste de Vontade contra o oponente. Caso ganhe, recebe +20 de Vontade. Caso perca, recebe -20 de Dano (a cada 10 níveis, os valores dobram). (Arco Curto)"),
        ("Sacrifício", "Caso entre na frente de um golpe, ganhe +10 de Vontade para cada 30 de dano recebido. (Arco Curto)"),
        ("Código de Honra", "Caso faça algo honroso aos olhos do mestre, ganha +20 de Vontade durante a batalha. (Arco Curto)"),
        ("Batalha Limpa", "Pode escolher igualar seus pontos de Vida a um oponente com menos Vida que você. Caso faça isso, ganha +5 de Vontade para cada 20 de Vida perdida. (Arco Curto)"),
        ("Heroísmo", "Ao entrar na frente de um golpe direcionado a um aliado ou civil, ganhe um contra-ataque não nomeado uma vez a cada 2 rodadas. (Arco Grande)"),
        ("Compaixão", "Para cada condição de status que seu oponente tiver, ganhe +15 de Vontade. (Arco Grande)"),
        ("Vontade Imposta", "Ao fazer um teste de Haki do Rei contra o oponente, caso ele perca, ficará com Fraqueza 1 grau maior por 3 rodadas e você ganha a diferença dos Hakis em Vontade (duração da batalha). (Arco de Incidente)"),
        ("O Último de Pé", "Seus aliados estiverem com menos da metade da Vida, dobre sua Vontade. (Arco de Incidente)"),
        ("Símbolo da Honra", "Seus aliados ganham sua Vontade natural como bônus de Dano e Resistência em suas ações. (Arco de Desastre)"),
        ("Moral Indomável", "Seus aumentos de Vontade são dobrados. (Arco de Desastre)"),
    ],
    "Duelista": [
        ("Golpe de Respeito", "Ao iniciar um duelo contra um alvo, seu dano aumenta em 15 a cada 5 acertos. (Arco Curto)"),
        ("Foco no Oponente", "Após realizar 2 ataques consecutivos no mesmo alvo, entra em estado de foco: recebe +5 de Acerto e Esquiva (acumulativo). (Arco Curto)"),
        ("Leitura de Ritmo", "Após o oponente errar um ataque contra você, ganhe +15 de Resistência para cada 5 níveis. (Arco Curto)"),
        ("Pressão de Duelo", "Após 2 turnos de duelo sem interferência, faça um Teste de Vontade contra o alvo. Ele rola reações com desvantagem se perder. (Arco Curto)"),
        ("Não Entrosa Não", "Caso um terceiro interfira em seu duelo, você tem direito a um golpe não nomeado contra ele. (Arco Grande)"),
        ("Sorte Vingança", "Ao tirar 15+ em um duelo, role 1d8. Caso tire 1 ou 8, ganhe +0,5x em dano. (Arco Grande)"),
        ("Pressão Crescente", "Para cada turno em sequência lutando contra o mesmo alvo em duelo, ganhe +5 em Dano e Acerto. (Arco de Incidente)"),
        ("Golpe Inegável", "Após permanecer 3 turnos em duelo sem interferência, pode declarar este golpe. No próximo ataque, ganhe +25 em Acerto para cada 10 níveis. (Arco de Incidente)"),
        ("Duelo Irrefutável", "Impõe um duelo absoluto por 2 turnos ao alvo. Nestes 2 turnos, seu crítico diminui em 2, e qualquer interferência no duelo perde metade do Acerto e Dano. (Arco de Desastre)"),
        ("Espelho de Combate", "Após ver um golpe do oponente e quando ele repetir esse golpe em outra ação, você recebe +1 dado em Esquiva e pode realizar um contra-ataque não nomeado com crítico diminuído em 2. (1 vez a cada 2 turnos). (Arco de Desastre)"),
    ],
    "Determinação": [
        ("Não Acabou", "A primeira vez que sua Vida chegaria a 1/4 ou menos, permanece exatamente em 1/4 da Vida. (Arco Curto)"),
        ("Persistir", "Quando falhar em um teste, pode realizar imediatamente uma nova tentativa com vantagem. Porém, nessa nova rolagem, resultados 16, 17 e 18 são considerados dados neutros (intervalo de 2 turnos). (Arco Curto)"),
        ("Eu Ainda Estou Aqui", "Ao chegar a 10% ou menos de Vida, não fica inconsciente por +1 turno e recebe +15 de Vontade por 25 de Vida perdida enquanto permanecer nessa condição (1 vez por batalha). (Arco Curto)"),
        ("Último Fôlego", "A primeira vez que entrar em estado de morrendo, pode se levantar com 1 de Vida, recebendo 1,5x em Dano, Intelecto e Resistência. (Arco Curto)"),
        ("Virada Determinante", "Ao ficar com menos de 1/4 de Vida, pode gastar uma Ação Tática; durante 3 turnos, suas rolagens têm vantagem e +50 por 10 níveis em Resistência. Não pode receber Fatigado. Uma vez por batalha. (Arco Grande)"),
        ("Recusa", "Ao estar com alguma condição de status, pode realizar um Teste de Vontade + Resistência contra a DT do efeito; se passar, negue-a. Intervalo de 2 turnos. (Arco Grande)"),
        ("Eu Não Caio", "As duas primeiras vezes que sua Vida chegar a 0, fique com 1 de Vida e receba +50 por 7 níveis em Dano, Velocidade e Resistência. (Arco de Desastre)"),
        ("Inquebrável", "Quando receber uma Condição Negativa, pode realizar um Teste de Vontade + Resistência contra DT grau da condição x50. Sucesso: reduz o Grau da condição em 2. (Arco de Desastre)"),
    ],
    "Egocêntrico": [
        ("Somente Isso?", "O primeiro dano que te abaixaria para menos de metade da Vida te deixa exatamente na metade de sua Vida. (Arco Curto)"),
        ("Ascensão do Todo Poderoso", "Para cada 150 pontos de atributo na ficha, ganhe 1 dado a mais. (Arco Curto)"),
        ("Minha Glória", "Caso o oponente fique com menos da metade da Vida em batalhas em grupo, ganhe +20 pontos para distribuir (duração da batalha). (Arco Curto)"),
        ("Nada me Abala", "Não consegue ter mais de três condições negativas, a menos que sejam de grau 2. (Arco Curto)"),
        ("Me Entretenha", "Ao deixar ser acertado por um golpe, no próximo ataque ganha +1 dado e +25 pontos para distribuir (duração da batalha). (Arco Grande)"),
        ("Sua Batalha é Comigo", "Caso o oponente tente atacar outro, ganhe um ataque de oportunidade sem reação. (Arco de Incidente)"),
        ("Superioridade Inata", "Ao enfrentar um inimigo com mais atributos, ganhe +50 pontos para distribuir e, para cada atributo maior que o seu atual, adicione +20 pontos no atributo relacionado. (Arco de Incidente)"),
        ("A Arma mais Forte", "Contra oponentes armados, ganhe +2 dados. Caso seu maior atributo entre Força, M.A. e Vontade seja menor que o M.A. inimigo, ganhe um bônus de 75 neste atributo. (Arco de Desastre)"),
        ("O Melhor", "Considere ganhos de atributo da Virtude como naturais. (Arco de Desastre)"),
    ],
    "Pacifista": [
        ("Desarme", "Faça um teste de Velocidade com vantagem contra o M.A. do oponente. Caso passe, jogue a arma longe. (Arco Curto)"),
        ("Golpe Leve", "Em caso de 18+, o alvo fica Fatigado por 2 turnos ao ser acertado. (Arco Curto)"),
        ("Bloqueio de Chi", "Em caso de 19+ no dado, escolha uma parte do corpo; o alvo ficará como se a tivesse perdido por 3 turnos. (Arco Curto)"),
        ("Fora dos Olhos", "Role um teste de Velocidade contra uma DT igual à Inteligência inimiga. Ao passar, fica furtivo até o oponente fazer um teste para te achar contra uma DT igual à sua Velocidade. (Arco Curto)"),
        ("Movimento Harmônico", "Ganhe 1/4 do Acerto do oponente em Esquiva. (Arco Grande)"),
        ("Mente Sã", "Role 1d4. Em sua próxima ação, você soma o resultado ao seu dado. Intervalo de 3 turnos. (Arco Grande)"),
        ("Lesão Forçada", "Oponentes sofrem de lesões ignorando imunidades. (Arco de Incidente)"),
        ("Misericórdia Ambígua", "Uma vez por rodada, tirará um aliado da frente de um golpe garantido e, durante a próxima rodada, o primeiro golpe direcionado ao oponente terá que fazer o mesmo com o inimigo. (Arcos de Incidente)"),
        ("Valsa Venenosa", "Passa a ganhar metade da Velocidade dos oponentes na sua. (Arco de Desastre)"),
        ("Campo de Misericórdia", "Seus oponentes rolam com desvantagem, mas as condições especiais não saem do grau 1. (Arco de Desastre)"),
    ],
    "Coletivista": [
        ("Todos por Um", "Ao fazer uma Ação em Conjunto para defender o aliado, ganhe +25 de bônus por membro da ação em conjunto. (Arco Curto)"),
        ("Unidos mais Fortes", "Em uma Ação em Conjunto para um contra-ataque, recebe +20 de dano por membro. (Arco Curto)"),
        ("Trabalho em Equipe", "Role 1d4. Se tirar par, aumenta a capacidade máxima de pessoas numa Ação em Conjunto em +1 pelo resto desta rodada. (Arco Curto)"),
        ("Efeito Mamada", "Para cada pessoa em uma Ação em Conjunto, ganha 20 de bônus. (Arco Curto)"),
        ("Apoio Moral", "Caso escolha ajudar um aliado a bloquear um ataque, pode somar sua Vontade no Bloqueio. (Arco Grande)"),
        ("Devolutiva", "Caso algum aliado seja alvo de um ataque, pode realizar um ataque para diminuir o dano que o aliado levaria (máximo 1/4 do dano). (Arco Grande)"),
        ("Escalação", "Para cada aliado em campo, recebe +25 de Inteligência e Vontade. (Arco de Incidente)"),
        ("Ressar", "Caso um aliado esteja em estado de Morrendo, pode somar Inteligência e Vontade para revivê-lo. (Arco de Incidente)"),
        ("Poder da Amizade", "Dobra o bônus do caminho do Coletivismo e pode ter 2 aliados a mais. (Arco de Desastre)"),
        ("Fogo Amigo Desligado", "Você e seus aliados não recebem efeito nem dano de Habilidades e Ataques de aliados de até nível 4. (Arco de Desastre)"),
    ],
    "Impulsividade": [
        ("Sem Pensar", "Pode declarar um ataque antes de realizado; o adversário ganha +1 dado na reação, mas caso acerte, tem +20 de dano a cada 5 níveis. (Arco Curto)"),
        ("Ataque Impulsivo", "Se atacar o inimigo mais próximo (ou o que te irritou mais) como sua Ação Padrão no primeiro turno, ganhe +25 de Velocidade a cada 10 níveis. (Arco Curto)"),
        ("Tô com Pressa", "Pode realizar um Teste de Deslocamento como ação livre (intervalo de 2 turnos). (Arco Curto)"),
        ("Ataque Frenético", "Ao ter realizado um Teste de Deslocamento, ganhe o resultado em Velocidade (1 uso a cada 5 turnos). (Arco Grande)"),
        ("Movimento Fantasma", "Quando um ataque é direcionado a você, pode fazer um Teste de Velocidade. Caso passe, o adversário tem desvantagem em rolagens no próximo turno. (Arco Grande)"),
        ("Estilo Descontrolado", "Se acertar o ataque, dê um movimento imediato e ganhe +50 de Velocidade; porém, caso erre, perca metade do Dano no próximo turno. (Arco de Incidente)"),
        ("Ritmo Cardíaco", "A cada 50 no resultado de seu Teste de Deslocamento, recebe +15 de Velocidade. (Arco de Incidente)"),
        ("Colapso Acelerado", "Seus testes de Deslocamento rolam o dobro de dados. (Arco de Desastre)"),
        ("O Plano é o Ataque", "Pode rolar um Teste de Deslocamento +1d4 antes de cada ataque. Caso tire números pares no d4, o resultado do teste vai para Acerto; em números ímpares, vai para Dano. (Arco de Desastre)"),
    ],
    # Na página da Virtude Colosso, o livro apresenta apenas habilidades marcadas
    # explicitamente como Faixa; por isso não há opções neste catálogo normal.
    "Colosso": [],
    "Persistente": [
        ("Últimas Forças", "Ao estar para desmaiar, fique com o máximo de acúmulos."),
        ("Ainda Consigo", "Se tirar falha crítica, aumente o limite de acúmulos em 2 (duração da batalha)."),
        ("Negação à Derrota", "Todo crítico que levar, ganhe 4 acúmulos."),
        ("Correntes Quebradas", "Pode sacrificar 20 pontos do seu maior atributo e aumentar seu limite de acúmulos em 3 (pode usar esta habilidade 3 vezes)."),
        ("Obstinação", "A cada 100 de Vida perdida, ganhe 4 acúmulos."),
        ("Escolhas em Momentos de Crise", "Se seu oponente tirar 2 críticos seguidos, poderá escolher entre ganhar 5 acúmulos ou aumentar o limite de acúmulos em 3."),
        ("Força Interior", "Para cada 25 naturais do seu maior atributo, aumente o limite de acúmulos em 1."),
        ("Forçar os Limites", "Para cada 25 do seu maior atributo natural, aumente o valor dos acúmulos em 10 pontos."),
        ("Vitória Amarga", "Se ao vencer uma batalha estiver a ponto de desmaiar, aumente os acúmulos permanentemente em 5."),
        ("Poder Interno", "Para cada nível de sua raça, aumente o valor dos acúmulos em +25."),
    ],
    "Redentor": [
        ("Mãos Calmantes", "Um aliado não levará danos mentais por 2 rodadas (intervalo de 2 rodadas após o efeito passar)."),
        ("Presença Reconfortante", "Caso um golpe acabasse com a Vida temporária e ainda causasse dano na Vida direta do aliado, seu aliado não tomará dano."),
        ("Imagem Conturbada", "Caso tire crítico em uma ação contra um inimigo, ele receberá Confusão por 2 rodadas."),
        ("Visão Angelical", "Caso você leve algum dano, pelo próximo turno seus aliados rolam com vantagem."),
        ("Tristeza Profunda", "Caso um aliado tire fracasso no próximo turno, ele rolará com desvantagem."),
        ("Velocidade Mestra", "Ao um aliado ser afligido por alguma condição de status negativa, role um teste de Velocidade (DT grau da condição de status x100); se passar, seu aliado não sofrerá desta condição."),
        ("Escudo Divino", "Recupere 2d4x10 do escudo da Vida temporária de todos em campo no final do seu turno."),
        ("Sussurros Angélicos", "Possa continuamente dar Sono a todos os inimigos enquanto sacrificar turnos. Se for acertado por um golpe, o efeito passa e não poderá mais usar esta habilidade pelo restante da batalha."),
    ],
    "Cativante": [
        ("Alma da Festa", "Poderá ser alvo de todos os ataques inimigos durante o próximo turno; se fizer isso, sua Velocidade é dobrada e seus aliados ganham 2 níveis de Motivação."),
        ("Força do Querer", "Quem receber 10 níveis de Motivação por sua causa poderá rolar com vantagem."),
        ("Pulga Infame", "Faça com que um inimigo, ao tirar um resultado neutro, tenha que rolar 2 dados e troque a rolagem dele pelo pior resultado (intervalo de 3 rodadas)."),
        ("Glorificação", "Aumente 5 níveis de Motivação de um aliado, porém ele será alvo de todos os inimigos por 2 rodadas."),
        ("Seduzir o Dragão", "Role um teste de Vontade contra a Vontade de um alvo. Se passar, o alvo passará a rolar com desvantagem por dois turnos; se falhar, ele rolará com vantagem."),
        ("Conexões Abrangentes", "Inimigos que tentarem te acertar rolam com desvantagem."),
        ("A Queda da Estrela", "Caso entre em Morrendo, todos seus aliados passam a rolar com vantagem, seus críticos diminuem em 1 e eles ganham 5 níveis de Motivação."),
        ("Bis", "Quando um aliado chegar a 15 níveis de Motivação, poderá receber +1 Ação Padrão ou Tática."),
        ("Mestre da Torcida", "Os ganhos de níveis de Motivação são dobrados."),
        ("Anatara Dekiru", "Escolha um aliado com Motivação; o valor da Motivação se converte dobrado em Acerto e Dano (um uso por batalha)."),
    ],
}


# Faixas específicas das Virtudes (somente o conteúdo da coluna "- Faixas" do livro).
# Formato: (Faixa, nome, descrição). Haki e técnicas gerais não entram neste catálogo.
FAIXAS_VIRTUDE_CATALOGO = {
"Ardiloso": [
("Branca","Visão Intermitente","Passará a ganhar +20 de Dano nos próximos 2 turnos. (Arco Curto)"),
("Branca","Pés de Pena","Após se esquivar, automaticamente entra em modo furtivo. (Arco Curto)"),
("Cinza","Golpe Baixo","Para cada 5 níveis, ganha +50 de dano neste golpe. (Arco Curto)"),
("Cinza","Sobressair","Perde o debuff desse golpe e, para cada 5 níveis, dá +20 de dano. (Arco Curto)"),
("Verde","Crítico Mortal","O crítico se torna 2,5x e o crítico para arrancar membro é 1 menor. (Arco Grande)"),
("Verde","Contra-Ataque Fulminante","O bônus do Contra-Ataque também conta para o Dano. (Arco Grande)"),
("Vermelha","Soco Hipotético","O Acerto é dobrado e ganha +50 de Dano a cada 10 níveis. (Arco de Incidente)")],
"Protetor": [
("Branca","Pele de Pedra","Além do bônus original, ao ser acertado, Armas perdem 1 dado respectivo a mais e a DT de Sangramento passa a ser 17+ no dado. (Arco Curto)"),
("Branca","Visão Intermitente","Pode gastar ação padrão; terá +20 em ações de sacrifício para cada 10 níveis e +45 de Resistência nessas ações. (Arco Curto)"),
("Cinza","Resiliência de Sangue","Caso o crítico inimigo seja 19 ou menos, role 2d4. Caso tire 1 em um deles, retorna o crítico do inimigo ao original. (Arco Curto)"),
("Cinza","Punho de Ferro","Além do efeito original, com 17+ em teste de bloqueio ganha Resistência de Aço; se já tiver, ganha +20 de Resistência a cada 45 de Resistência natural. (Arco Curto)"),
("Verde","Corpo Fechado","Além do efeito original, em qualquer ação defensiva, role o dobro de dados. (Arco Grande)"),
("Verde","Contenção Muscular","Além do efeito original, ao bloquear 60% do dano, pode prender o oponente usando Resistência em vez de Força. (Arco Grande)"),
("Vermelha","Sacrifício Total","Além do efeito original, pode usar os bônus em Ações Defensivas, mantendo os malefícios. (Arco de Desastre)"),
("Vermelha","Muralha","Diferente do efeito original, role 3d8. Com 1 ou 8 em um deles, não é afetado por habilidades e ignora 75% do dano. (Arco de Desastre)")],
"Brutal": [
("Branca","Crítico Vital","Além do efeito original, o alvo tem desvantagem em testes para resistir a perdas de membro. (Arco Curto)"),
("Branca","Foco Letal","Diferente do original, gasta a ação tática do turno e a do próximo, em vez da padrão. (Arco Curto)"),
("Cinza","Golpe Destrutivo","Além do efeito original, também passa a causar Sangramento Grau 2. (Arco Curto)"),
("Cinza","Golpe Baixo","Diferente do efeito original, cede esta e a próxima ação tática e aumenta o efeito por 3 turnos. (Arco Curto)"),
("Verde","Crítico Mortal","Além do efeito original, críticos dão +20 de dano para cada 5 níveis e arrancam membros com 19+. (Arco Grande)"),
("Verde","Combate Fechado","Passa a ser 2x de dano e recebe Fraqueza grau 2; gastando ação padrão, dura 2 turnos, mas depois fica Fadigado. (Arco Grande)"),
("Azul","Resiliência Total","A Penalidade do Estado de Lesão se converte em bônus nos resultados de Dano. (Arco de Incidente)"),
("Azul","Golpe Máximo","No próximo turno, ficará Fadigado em vez de sacrificar o turno atual, e o oponente fica com Sangramento grau 3. (Arco de Incidente)"),
("Vermelha","Sacrifício Total","Diferente do original, aumenta para 3,5x; role 1d8 e com 1 ou 8 não ficará Fadigado. (Arco de Desastre)"),
("Vermelha","Speedblitz","Diferente do original, gasta a ação tática deste e do próximo turno, e soma Força no Acerto e em Velocidade. (Arco de Desastre)")],
"Sagacidade": [
("Branca","Pés de Pena","Além do efeito original, rola 1 dado a mais em Esquiva e +1 dado em Deslocamento da habilidade. (Arco Curto)"),
("Branca","Visão Intermitente","Diferente do efeito original, gasta ação tática e ganha +2 em Intelecto e Velocidade para cada 2 níveis. (Arco Curto)"),
("Cinza","Sucesso Vigente","Além do efeito original, tirando 15+ o próximo golpe também soma o dano perdido pela Virtude em Intelecto. (Arco Curto)"),
("Cinza","Sobressair","Diferente do efeito original, poderá dar um golpe nomeado. (Arco Curto)"),
("Verde","Movimentação de Disparo","Além do efeito original, ganha uma rerrolagem de esquiva a cada 2 turnos. (Arco Grande)"),
("Verde","Contra-Ataque Fulminante","Além do efeito original, no contra-ataque, some metade da Velocidade no Intelecto nesta ação. (Arco Grande)"),
("Azul","Sucesso Proclamado","Além do efeito original, pode ser usado +1 vez em sequência. (Arco Incidente)"),
("Azul","Golpe Certeiro","O número tirado x10 vira aumento em Velocidade; pode substituir caso tire um número melhor. (Arco Incidente)"),
("Vermelha","Leitura de Campo","Além do efeito original, para cada movimentação aliada ganha +5 de Intelecto (duração da batalha). (Arco de Desastre)"),
("Vermelha","Speedblitz","Pode gastar a ação tática para fazer o efeito durar 3 turnos. (Arco de Desastre)")],
"Honrado": [
("Branca","Foco Letal","Além do efeito original, caso seja seu primeiro golpe, ativa com ação tática. (Arco Curto)"),
("Branca","Pele de Pedra","Além do efeito original, pode fazer Teste de Vontade (DT: último golpe recebido); se passar, diminui em 1 o grau de Sangramento. (Arco Curto)"),
("Cinza","Sucesso Vigente","Além do efeito original, suas ações neutras ganham metade de sua Vontade por um turno. (Arco Curto)"),
("Cinza","Golpe Baixo","Ao ceder um turno, diminui pela metade os próximos dois golpes que te acertarem. (Arco Curto)"),
("Verde","Contenção Muscular","Durante os turnos presos, o alvo leva sua Vontade como Dano. (Arco Grande)"),
("Verde","Combate Fechado","Sua Vontade conta como Resistência e não é afetada durante o Combate Fechado. (Arco Grande)"),
("Verde","Sucesso Proclamado","Enquanto a diferença de HP na batalha for menor que 1/4, ganha um dado a mais ao rerolar. (Arco de Incidente)"),
("Azul","Golpe Titânico","Ao acertar um golpe 15+ no dado, dá sua Vontade natural como dano por 3 turnos. (Arco de Incidente)"),
("Vermelha","Soco Hipotético","Você avisa o oponente do golpe; o resultado da reação dele é dobrado e você ganha +15 de Vontade para cada 2 níveis. (Arco de Desastre)"),
("Vermelha","Sacrifício Total","Diferente do efeito original, ganha x4 e metade de sua Vontade, e Fadigado só por 1 turno. (Arco de Desastre)")],
"Duelista": [
("Branca","Fluxo Constante","Tem efeito original, mas em duelo equilibrado o dano aumenta +3 para cada 2 níveis. (Arco Curto)"),
("Branca","Visão Intermitente","Em duelo direto, recebe também +5 por cada Esquiva feita com sucesso durante esse efeito. (Arco Curto)"),
("Cinza","Sucesso Vigente","Em Duelo Justo, seu crítico diminui em 1. (Arco Curto)"),
("Cinza","Sobressair","O golpe passa a causar x2,5 em crítico. (Arco Curto)"),
("Verde","Crítico Mortal","Em Duelo Justo, cause x3 de dano em críticos e reduza a Resistência do alvo em 10 por crítico acertado. (Arco Grande)"),
("Verde","Combate Fechado","Pode permanecer com a Fraqueza por mais turnos e seu crítico diminui em 1 enquanto mantiver a Fraqueza. (Arco Grande)"),
("Azul","Golpe Certeiro","Bônus muda para x2 e ignora metade da Esquiva do alvo. (Arco de Incidente)"),
("Azul","Golpe Máximo","Crítico diminui em 1 e pode carregar o ataque para ganhar o bônus de Liberação de Energia. (Arco de Incidente)"),
("Vermelha","Speedblitz","Dobra o Acerto e não pode ser contra-atacado. (Arco de Desastre)"),
("Vermelha","Soco Hipotético","Em Duelo Justo, se o alvo falhar, perde a reação e rola com desvantagem nos próximos 3 turnos; seu ataque ignora reações no próximo turno. (Arco de Desastre)")],
"Determinação": [
("Branca","Fluxo Constante","Além do efeito original, caso tire 15+, o próximo sucesso ocorre com 14; o bônus aumenta +25 para cada 10 níveis. (Arco Curto)"),
("Branca","Foco Letal","Além do funcionamento original, recebe +1,5 em Resistência até o próximo turno. (Arco Curto)"),
("Cinza","Resiliência de Sangue","Além do efeito padrão, uma vez por batalha pode reduzir o Grau do Sangramento em 1. (Arco Curto)"),
("Cinza","Sobressair","Além do funcionamento original, se acertar o golpe, recebe +10 de Resistência por número no dado até o final do próximo turno. (Arco Curto)"),
("Verde","Contra-Ataque Fulminante","Caso erre o contra-ataque, some o bônus duas vezes no próximo turno. (Arco Grande)"),
("Verde","Combate Fechado","O bônus de Dano aumenta para +75 para cada 12 níveis; se acertar, pode manter o efeito até o próximo turno. (Arco Grande)"),
("Azul","Sucesso Proclamado","Além do funcionamento original, a rolagem passa a ser feita com 1d+; se o resultado for 15+, recebe +35 de bônus por 7 níveis. (Arco de Incidente)"),
("Azul","Golpe Máximo","Ao usar e acertar, pode escolher não receber imediatamente Fatigado; enquanto acertar golpes, retarda a condição +1 turno. Ao errar, fica Fatigado por 2d rodadas retardadas. (Arco de Incidente)"),
("Vermelha","Sacrifício Total","Antes de receber a condição, teste Vontade + Resistência contra DT de turnos x20; sucesso evita a condição e dá +40 por 7 níveis no próximo ataque. (Arco de Desastre)")],
"Egocêntrico": [
("Branca","Fluxo Constante","Em vez de 15+, precisa somente de 13+; se tirar 16+ na segunda rolagem, distribui 15 pontos extras (duração da batalha). (Arco Curto)"),
("Branca","Foco Letal","Gasta ação tática deste e do próximo turno; ao acertar na próxima ação/reação, distribui 15 pontos extras (duração da batalha). (Arco Curto)"),
("Cinza","Punho de Ferro","Para quebrar aço demanda 2 golpes e consome 2 dados a mais de durabilidade; contra armado, escolhe MA, Força ou Elemento. Se superar o MA inimigo, ganha 1d+. (Arco Curto)"),
("Cinza","Sobressair","Além do efeito original, poderá rolar com Força a curta distância e o golpe não terá penalidade. (Arco Curto)"),
("Verde","Combate Fechado","Ao ativar, role com +1d e não leve a penalidade se errar. (Arco Grande)"),
("Azul","Sucesso Proclamado","Ao rerrolar o dado, rerole com +3 dados. (Arco de Incidente)"),
("Azul","Redirecionamento Elemental","Role o teste e, se passar, ganhe 2d+ por 3 turnos. (Arco de Incidente)"),
("Vermelha","Liberação Corporal","A transformação dura 5 turnos e pode ser usada até duas vezes; ao ativar modo, ganha bônus de 30 pontos nos atributos. (Arco de Desastre)"),
("Vermelha","A Arma mais Forte","Contra oponentes armados, ganha +2 dados. Se seu maior atributo entre Força, M.A. e Vontade for menor que o M.A. inimigo, ganha +75 nesse atributo. (Arco de Desastre)"),
("Vermelha","O Melhor","Considere ganhos de atributo da Virtude como naturais. (Arco de Desastre)")],
"Pacifista": [
("Branca","Pés de Pena","Ganha +2 dados em Esquiva e, a cada 4 dados de Deslocamento, ganha 1 dado a mais de Deslocamento. (Arco Curto)"),
("Branca","Foco Letal","Diferente do efeito original, ganha +15 de Dano e Inteligência em contra-ataques para cada contra-ataque no mesmo alvo. (Arco Curto)"),
("Cinza","Punho de Ferro","Diferente do original, faça teste de Velocidade contra golpes de armas de fogo; se tirar metade do resultado, ignore o restante do dano. (Arco Curto)"),
("Cinza","Golpe Baixo","Ao acertar este golpe, o alvo perde metade da Resistência em Vida enquanto estiver Fadigado. (Arco Curto)"),
("Verde","Movimentação de Disparo","Além do efeito original, ganha +10 em Esquiva; média distância +20 e longa distância +30; bônus dobra a cada 5 níveis. (Arco Grande)"),
("Verde","Contra-Ataque Fulminante","Além do efeito original, role o teste com vantagem e crítico 1 menor. (Arco Grande)"),
("Azul","Resiliência Total","Ao estar sob alguma lesão, ganha +75 a cada 20 níveis em Velocidade. (Arco de Incidente)"),
("Azul","Redirecionamento Elemental","Troque o teste para Velocidade e, se passar, devolve ao inimigo a parte não defendida como dano neutro. (Arco de Incidente)"),
("Vermelha","Leitura de Campo","Aumenta para 3 turnos; durante esses turnos, dobre sua Velocidade. (Arco de Desastre)"),
("Vermelha","Sacrifício Total","A Liberação de Energia se torna 3,5x, porém você recebe 1/4 do dano causado. (Arco de Desastre)")],
"Coletivista": [
("Branca","Foco Letal","Passe o bônus para um aliado; caso ele tire 15+, ganha o bônus duas vezes. (Arco Curto)"),
("Branca","Visão Intermitente","Passe o bônus para aliados; se esse bônus for a razão do acerto, ganha +20 de Vontade para cada 5 níveis. (Arco Curto)"),
("Cinza","Golpe Baixo","Caso acerte no próximo ataque em conjunto, aplica os debuffs do Golpe Baixo. (Arco Curto)"),
("Cinza","Sobressair","Caso seja alvo de ataque e um aliado tente te proteger, ele rola com vantagem. (Arco Curto)"),
("Verde","Contra-Ataque Fulminante","Ao fazer Contra-Ataque em Conjunto, recebe +20 em Acerto por pessoa no golpe. (Arco Grande)"),
("Verde","Contenção Muscular","Ao usar como Ação em Conjunto, o alvo fica preso até 3 turnos em vez de 2. (Arco Grande)"),
("Azul","Sucesso Proclamado","Em Ação em Conjunto, participantes podem rerolar o dado uma vez. (Arco de Incidente)"),
("Azul","Redirecionamento Elemental","Pode redirecionar dano que iria a um aliado, dividindo-o entre quem participar. (Arco de Incidente)"),
("Vermelha","Leitura de Campo","Aliados recebem 1 dado a mais e crítico diminui em 1. (Arco de Desastre)"),
("Vermelha","Muralha","Role 1d6; em número par, habilidades não terão efeitos nos aliados e o dano divide igualmente entre participantes de ação em conjunto. (Arco de Desastre)")],
"Impulsividade": [
("Branca","Pés de Pena","Além do efeito original, concede +20 de Velocidade para cada 5 níveis. (Arco Curto)"),
("Branca","Fluxo Constante","Além do efeito original, se movimentar antes do segundo dado faz rolar com vantagem. (Arco Curto)"),
("Cinza","Golpe Destrutivo","Se tiver se movimentado antes de atacar, ganha +35 de Velocidade até o próximo turno. (Arco Curto)"),
("Cinza","Sobressair","Se passar, realiza golpe não nomeado sem penalidade e aumenta Velocidade em 50 para cada 12 níveis. (Arco Curto)"),
("Verde","Movimentação de Disparo","Se movimentar antes de atacar concede +25 de Velocidade a cada 6 níveis e ignora 1/4 da diminuição de Acerto da Virtude. (Arco Grande)"),
("Verde","Combate Fechado","Pode realizar avanço imediato e recebe +50 de Velocidade até o próximo turno (intervalo 3 rodadas). (Arco Grande)"),
("Azul","Golpe Máximo","Se movimentar antes do ataque e acertar, pode realizar segundo ataque com dobro de dano e metade do Acerto. (Arco de Incidente)"),
("Azul","Sucesso Proclamado","Se a nova rolagem for 13+, ganha +25 de Velocidade. (Arco de Incidente)"),
("Vermelha","Speedblitz","Pode rolar Teste de Deslocamento; o ataque recebe o resultado como bônus de dano. (Arco de Desastre)"),
("Vermelha","Sacrifício Total","Além do efeito original, recebe 3,5x de bônus; se acertar, ganha metade da Velocidade atual em Velocidade. (Arco de Desastre)")],
"Colosso": [
("Não especificada","Pele de Pedra","Caso fique com Sangramento, adicione o dano de Sangramento em sua Defesa (uma vez a cada 4 rodadas)."),
("Não especificada","Bloqueio Habilidoso","Adicione seu nível em sua Defesa."),
("Não especificada","Estabilidade","Pode diminuir o grau de uma condição que esteja te afligindo; se conseguir, ganha +10 de Defesa. Apenas diminui, não remove a condição."),
("Não especificada","Pressão de Nível","A cada 2 usos dessa habilidade, some seu nível em Defesa."),
("Não especificada","Parede de Experiência","Ao realizar esta habilidade, role 1d4; caso tire 1, some metade do resultado à Defesa."),
("Não especificada","Goleiro Póstumo","Se o golpe direcionado a você acertar, pode somar o dano dele à sua Defesa (uma vez a cada 5 rodadas)."),
("Não especificada","Detonação Final","Neste golpe, some sua Defesa natural."),
("Não especificada","Mãos Ásperas","O dano devolvido ignora Defesa Física natural."),
("Não especificada","Sacrifício Total","Se for acertado enquanto Fadigado, dê sua Defesa de dano a quem te atacou."),
("Não especificada","Muralha","Ganhe o valor do dado x100 em Defesa (cooldown de 5 rodadas).")],
"Persistente": [
("Não especificada","Fluxo Constante","Caso tire 2 fracassos seguidos, aumente o limite de acúmulos em +1 (o aumento por este método é de 3 acúmulos)."),
("Não especificada","Foco Letal","Se gastar a ação, os bônus dos acúmulos sobem de +15 para +20 neste golpe."),
("Não especificada","Sucesso Vigente","Se tirar 5 ou 4 como neutros, ganhe 2 acúmulos."),
("Não especificada","Estabilidade","Caso esteja com Fraqueza, cada turno com Fraqueza concede 1 acúmulo."),
("Não especificada","Contra-Ataque Fulminante","Se no contra-ataque gastar acúmulos, eles valerão 25 em vez de 15."),
("Não especificada","Fim da Fraqueza","Se estiver com Sangramento ou Fraqueza, o limite de acúmulos aumenta em 2."),
("Não especificada","Sucesso Proclamado","Considere os dados negativos em rerrolagens para ganhar acúmulos."),
("Não especificada","Resiliência Total","Ao tirar fracasso, poderá desconsiderar os valores negativos (intervalo de 2 rodadas)."),
("Não especificada","Sacrifício Total","Ao usar Liberação de Energia, os valores dos acúmulos serão 3x."),
("Não especificada","Liberação Corporal","A quantidade de acúmulos será aumentada em 1 a cada 35 de Vontade.")],
"Redentor": [
("Não especificada","Bloqueio Habilidoso","Cure seu nível de Vida Temporária que deu a um aliado."),
("Não especificada","Ferida Arisca","Se seu aliado fizer um oponente sangrar, adicione +1d20 no dano de Sangramento."),
("Não especificada","Pressão de Nível","Adicione seu nível x10 ao limite das barras de Vida Temporária aliadas geradas por você."),
("Não especificada","Acerto ao Indefeso","Se o oponente chegar à metade da Vida, teste Vontade contra Intelecto dele; se passar, fica com Sono até ser acertado por dois golpes +15."),
("Não especificada","Movimentação de Disparo","Se aliado levar dano diretamente na Vida, role 1d4; com 1 ou 4 recebe 1/4 da Vida Temporária que você aplica."),
("Não especificada","Parede de Experiência","A Vida Temporária que você aplica leva metade do dano."),
("Não especificada","Mãos Ásperas","Ao gastar ação tática, recupere 1/4 da Vida Temporária que deu a um aliado."),
("Não especificada","Sacrifício Total","A Vida Temporária passa a ter o dobro do valor original."),
("Não especificada","Liberação Corporal","Faça com que um aliado possa entrar em um modo sem custo; perca seus dois próximos turnos.")],
"Cativante": [
("Não especificada","Bloqueio Habilidoso","Cure seu nível de Vida Temporária que deu a um aliado."),
("Não especificada","Fluxo Constante","Se acertar dois +15 seguidos, seus aliados rolam com vantagem por 2 rodadas."),
("Não especificada","Golpe Baixo","Em vez de dar o debuff, dê aos aliados +3 níveis de Motivação."),
("Não especificada","Acerto ao Indefeso","Dê Confusão por 2 rodadas se seu oponente tirar -5 no dado."),
("Não especificada","Contra-Ataque Fulminante","Seus aliados passam a rolar contra ataques com vantagem."),
("Não especificada","Fim da Fraqueza","Remova Fraqueza de um aliado; ele ganha 2 níveis de Motivação."),
("Não especificada","Resiliência Total","Sempre que levar dano, conceda 5 níveis de Motivação a um aliado."),
("Não especificada","Golpe de uma Semana","Em vez do efeito original, para cada turno carregando conceda 2 níveis de Motivação."),
("Não especificada","Soco Hipotético","Ao acertar um golpe com Soco Hipotético, o oponente fica Confuso por 3 rodadas."),
("Não especificada","Leitura de Campo","Sempre que um aliado se movimentar tendo Leitura de Campo ativa, também ganha 2 níveis de Motivação.")]
}

# Catálogo geral de Faixas do Estilo de Luta (páginas 27 a 31 do livro).
# Formato por técnica: (nome, descrição, requisito opcional).
FAIXAS_GERAIS_CATALOGO = {
"Faixa Branca": {"slots": 5, "requisito": "Ter seu próprio Estilo de Luta; a cada 2 níveis pode pegar uma habilidade nova.", "habilidades": [
("Aumento de Força Simples", "+20 em Força.", ""), ("Aumento de Resistência Simples", "+20 em Resistência.", ""), ("Aumento de Velocidade Simples", "+20 em Velocidade.", ""), ("Aumento de Acerto Simples", "+20 em Acerto Corpo-a-Corpo.", ""),
("Crítico Vital", "Em caso de crítico, o resultado recebe +10 para cada 5 níveis antes de multiplicar.", ""), ("Fluxo Constante", "Caso tire 2 dados de 15+, o segundo dado terá seu nível no resultado de dano.", ""), ("Pés de Pena", "Rola um dado a mais para testes de Movimento e Esquiva.", ""), ("Pele de Pedra", "Caso seja alvo de ataque cortante e o atacante tire 15 ou menos no dado, você não fica com Sangramento Grau 1.", ""), ("Foco Letal", "Caso gaste sua ação padrão para se concentrar, seu próximo ataque Dado Neutro será considerado Sucesso.", ""), ("Visão Termitente", "Gasta 1 ação padrão para, nas 2 próximas ações, ter +Acerto equivalente ao seu nível.", ""), ("Bloqueio Habilidoso", "Some seu nível em testes de bloqueio.", ""), ("Socos Velozes", "Adicione 1d2 em golpes Multi-Hit a mais por d20.", ""), ("Força de Pegada", "Arremesso tem 2d6 a mais de dano e Acerto para cada 40 de Força.", ""), ("Ferida a Risca", "Adicione 1d12 a mais de Sangramento em danos que causem este status.", "") ]},
"Faixa Cinza": {"slots": 5, "requisito": "A cada 3 níveis, ganhe uma habilidade nova.", "habilidades": [
("Aumento de Força Básico", "Ganha +30 em Força.", "Aumento de Força Simples"), ("Aumento de Resistência Básico", "Ganha +30 em Resistência.", "Aumento de Resistência Simples"), ("Aumento de Velocidade Básico", "Ganha +30 em Velocidade.", "Aumento de Velocidade Simples"), ("Aumento de Acerto Básico", "Ganha +30 em Acerto Corpo-a-Corpo.", "Aumento de Acerto Simples"),
("Sucesso Vigente", "Se em um golpe tirar 15+, no próximo os resultados 5 e 4 serão considerados neutros.", ""), ("Resiliência de Sangue", "O Sangramento causado por Crítico durará somente 2 rodadas.", ""), ("Punho de Ferro", "Quebra metal com as mãos após 5 golpes; aumenta o dano de durabilidade de Arsenais em mais um dado.", ""), ("Golpe Destrutivo", "Ao tirar 15+ num dado, em vez de +1,5x, ganha +1,7x de aumento.", ""), ("Golpe Baixo", "Ao ceder 1 turno, se acertar ataque no próximo turno, o alvo fica com debuff de Lesão por 2 turnos.", ""), ("Sobressair", "Se for alvo de ataque, teste Velocidade contra o ataque; se passar, acerta golpe não nomeado com metade do Dano.", ""), ("Batalha Corpo a Corpo", "Some metade de sua Força em Acerto.", ""), ("Estabilidade", "Caso esteja com Fraqueza 1, 15+ no dado te tira da condição.", ""), ("Pressão de Nível", "Diminua seu nível do dano do próximo golpe inimigo (cooldown 2 turnos).", ""), ("Detonação Potente", "Seu nível x10 é somado em seu Dano uma vez por batalha.", ""), ("Acerto ao Indefeso", "Ao acertar oponente com Sangramento ou Fraqueza, +20 de Dano a cada 10 níveis.", ""), ("Pancadão", "Ao usar objeto como arma, ganha +25 de Acerto e Dano; se grande +50, se gigante +100.", "") ]},
"Faixa Verde": {"slots": 7, "requisito": "A cada 5 níveis, ganhe uma habilidade nova.", "habilidades": [
("Aumento de Força Intermediário", "Ganha +45 em Força.", ""), ("Aumento de Resistência Intermediário", "Ganha +45 em Resistência.", ""), ("Aumento de Velocidade Intermediário", "Ganha +45 em Velocidade.", ""), ("Aumento de Acerto Intermediário", "Ganha +45 em Acerto Corpo-a-Corpo.", ""), ("Crítico Mortal", "Crítico se torna 2,2x e critica com 19, mas não arranca membro se não for 20 no dado.", "Crítico Vital"), ("Movimentação de Disparo", "+2d8 para Locomoção e ganha Nível x2 em Esquiva.", "Pés de Pena"), ("Corpo Fechado", "Imunidade a Sangramento Grau 1 e +50 na Ação de Bloqueio.", ""), ("Contra-Ataque Fulminante", "+40 a cada 10 níveis no Contra-Ataque (não vai para o dano).", ""), ("Contenção Muscular", "Teste de Força contra o oponente; se passar, alvo perde 1 turno, máximo 2 turnos preso, podendo testar para sair antes.", ""), ("Combate Fechado", "Pode dar +1,5x de Dano, porém no próximo turno leva dobro de dano a mais, mesmo se errar.", ""), ("Mestre em Combate", "Some Força em Acerto.", "Batalha Corpo a Corpo"), ("Parede de Experiência", "Uma vez a cada 3 rodadas pode defender com bônus de nível x10.", ""), ("Goleiro Póstumo", "Golpes a longa distância contra você diminuem seu dano por seu nível x5.", ""), ("Mestre Estrangulador", "O dano de sufocamento começa a contar imediatamente ao acertar o golpe.", ""), ("Fim da Fraqueza", "Ganhe 10 de dano a cada 35 de Força contra oponentes com Sangramento ou Fraqueza.", "Acerto ao Indefeso") ]},
"Faixa Azul": {"slots": 7, "requisito": "A cada 7 níveis, pegue uma habilidade nova.", "habilidades": [
("Aumento de Força Avançado", "Ganha +60 em Força.", ""), ("Aumento de Resistência Avançado", "Ganha +60 em Resistência.", ""), ("Aumento de Velocidade Avançado", "Ganha +60 em Velocidade.", ""), ("Aumento de Acerto Avançado", "Ganha +60 em Acerto Corpo-a-Corpo.", ""), ("Sucesso Proclamado", "Se tirar de 5 a 2, poderá rerolar o dado; não pode ser usado 2 vezes em sequência.", "Sucesso Vigente"), ("Resiliência Total", "Torna-se imune a estados de Lesão.", "Resiliência de Sangue"), ("Golpe Titânico", "Quebra metal com as mãos (consome +50 de Durabilidade de Arsenais) e adiciona metade da defesa geral do alvo no Dano.", "Punho de Ferro"), ("Golpe Máximo", "Ao tirar 15+ num dado, ganha +1,7x de aumento; pode sacrificar um turno para próximo ataque ter bônus de Liberação de Energia.", "Golpe Destrutivo"), ("Golpe Certeiro", "Role 1d8; tirando de 2 a 7, seu Acerto ganha bônus de 50%.", ""), ("Redirecionamento Elemental", "Ao reagir a ataque Elemental, teste Resistência; se resistir a pelo menos 60% do Dano, anula o restante.", ""), ("Velocidade Mestra", "Ganha 1d nível x2 em Velocidade no começo da batalha.", ""), ("Golpe de uma Semana", "Escolha um golpe e carregue por 1d6 turnos; ganha +25 de Acerto e Dano por turno.", ""), ("Detonação Final", "Adicione seu nível x10 em seus golpes a cada 3 turnos.", "Detonação Potente"), ("Soco Milha", "Para cada d20 em golpes Multi-Hit, ganha 1d12 a mais.", "Socos Velozes"), ("Mãos Ásperas", "Devolva 2d20 de dano para cada 45 de Defesa + Força que possuir em quem te acertar golpe corpo a corpo.", "") ]},
"Faixa Vermelha": {"slots": 12, "requisito": "A cada 12 níveis, pegue uma habilidade nova.", "habilidades": [
("Aumento de Força Especialista", "Ganha +80 em Força.", ""), ("Aumento de Resistência Especialista", "Ganha +80 em Resistência.", ""), ("Aumento de Velocidade Especialista", "Ganha +80 em Velocidade.", ""), ("Aumento de Acerto Especialista", "Ganha +80 em Acerto Corpo-a-Corpo.", ""), ("Soco Hipotético", "O alvo faz teste de Inteligência contra seu Acerto; se não tirar pelo menos metade, não poderá realizar reação contra seu ataque.", ""), ("Leitura de Campo", "Gasta ação tática; quando o oponente se movimentar, ganha +75 de Acerto nos próximos 2 turnos.", ""), ("Sacrifício Total", "Pode usar Liberação de Energia com 3x de bônus, mas fica 2 turnos Fadigado.", ""), ("SpeedBlitz", "Gasta Ação Padrão e soma Velocidade no Acerto e Dano do próximo golpe.", ""), ("Liberação Corporal", "Para entrar em modo, não terá custo, mas transformação dura somente 3 turnos; uma vez por batalha.", ""), ("Muralha", "Ao ser alvo de ataque ou habilidade, role 1d4; em números pares, a habilidade não afeta e nega 50% do dano.", "") ]},
"Faixa Preta": {"slots": 15, "requisito": "A cada 25 níveis, pegue uma habilidade nova.", "habilidades": [
("Aumento de Força Mestre", "Ganha +100 em Força.", ""), ("Aumento de Resistência Mestre", "Ganha +100 em Resistência.", ""), ("Aumento de Velocidade Mestre", "Ganha +100 em Velocidade.", ""), ("Aumento de Acerto Mestre", "Ganha +100 em Acerto Corpo-a-Corpo.", ""), ("Crítico Final", "+3x no Crítico e critica com 18, porém não arranca membro se não for 20 no dado.", "Crítico Mortal"), ("Contra-Ataque Absoluto", "+50 no Contra-Ataque; role 1d6 e, com 2 a 5, em vez de 1,5x ganha 2x.", "Contra-Ataque Fulminante"), ("Skywalker", "+4d8 para Locomoção, ganha capacidade de voar e +10 turnos de voo adicionais.", "Movimentação de Disparo"), ("Combate Mortal", "Pode dar +2,5x de Dano, porém nos 2 próximos turnos leva 1,5x de dano a mais, mesmo se errar.", "Combate Fechado"), ("Sucesso Definido", "Se tirar de 5 a 2, poderá rerolar o dado, podendo ser usado 3 vezes em sequência; pode rolar Cara ou Coroa para rerolar caso tire Cara.", "Sucesso Proclamado"), ("Golpe Soberano", "Pode quebrar metal com as mãos; consome +50 de Durabilidade de Arsenais e armas até grau 1 aguentam no máximo 5 hits; golpes adicionam toda a defesa geral do alvo no Dano.", "Golpe Titânico"), ("Golpe Irrestrito", "Liberações de Energia não deixam Fatigado se, em 1d8, tirar de 2 a 7.", "Golpe Máximo"), ("Fortaleza Total", "Ao ser alvo de ataque ou habilidade, role 1d8; com 2 a 7, a habilidade não afeta e nega 50% do dano.", "Muralha") ]}
}

TRILHAS_HAKI = {"armamento": "Armamento", "visao": "Visão", "rei": "Rei"}

def criar_virtudes_padrao():
    return {
        nome: {"descricao": dados["descricao"], "efeito": dados["efeito"],
               "habilidades": [], "habilidades_catalogo": [], "faixas": [], "haki": {trilha: [] for trilha in TRILHAS_HAKI}}
        for nome, dados in TEXTOS_VIRTUDES.items()
    }



# ===============================
# CONFIGURAÇÃO
# ===============================
st.set_page_config(page_title="Ficha de Personagem - OnePica RPG", layout="wide")

st.title("Ficha de Personagem - One Pica RPG")

st.markdown("""
<style>
img {
    border-radius: 50%;
}
</style>
""", unsafe_allow_html=True)

st.markdown("""
<style>
.avatar-img div img {
    transition: 0.25s ease;
    cursor: pointer;
}

.avatar-img div img:hover {
    transform: scale(2.2);
    position: relative;
    z-index: 999;
}
</style>
""", unsafe_allow_html=True)
st.markdown("""
<style>
.avatar-img {
    overflow: visible !important;
}
</style>
""", unsafe_allow_html=True)



st.markdown("---")


# ===============================
# CATÁLOGO DE AKUMA NO MI — LIVRO 1.4.0
# Cada árvore é independente; Paramecia Especial pode combinar árvores
# Paramecia, respeitando a ordem de aquisição descrita no livro.
# ===============================
FRUTAS_CATALOGO = {
    "Logia": [
        ("Expandir Campo", "Expande o campo em 1d4 metros a cada 10 de Elemento. Dentro dele, o dano de golpes elementais aumenta em 5 por nível."),
        ("Cura Elemental", "Recupera 1d50 de Vida a cada 50 de Elemento ao entrar em contato com uma fonte natural do seu Elemento."),
        ("Reforço Elemental", "Golpes de Elemento ganham bônus de 15 a cada 5 níveis."),
        ("Aumento de Campo", "Aumenta o campo de 1d6 para 2d6 e aumenta o bônus de 5 por nível para 10."),
        ("Esquiva Logia", "Se seu Haki da Visão for maior que o do atacante, automaticamente esquiva pelo Efeito Logia."),
        ("Reforço Elemental 2", "O bônus de Golpes Elementais aumenta de 20 a cada 5 turnos para 25."),
        ("Aumento de Campo 2", "O bônus do Campo aumenta para 20 por nível; outras Logias recebem 10 por nível dentro da sua área."),
        ("Reforço Elemental 3", "O bônus de Golpes Elementais muda para dobrar o resultado."),
        ("Poder Total", "Recebe um Golpe Colossal de Liberação de Energia."),
    ],
    "Zoan Padrão": [
        ("Transformação Bestial", "Elemento será adicionado em Força, Resistência e Velocidade ao ativar um Modo."),
        ("Incremento Animal", "No Modo Híbrido, ganha +5 em Velocidade a cada 5 níveis. Na forma Completa, ganha +10 em Força e Resistência a cada 5 níveis."),
        ("Rugido Animal", "Um golpe que usa Vontade e causa Dano Sonoro."),
        ("Vigor Animal", "Os bônus dos Modos aumentam em +2 por nível."),
        ("Masterização Bestial", "O Elemento será somado em Força, Resistência e Velocidade com +10 a cada 5 níveis ao ativar um Modo."),
        ("Instinto Primitivo", "Ao ficar com menos da metade da Vida, ganha +20 em Força, Resistência e Velocidade a cada 5 níveis."),
        ("Incremento Animal 2", "Forma Híbrida: ganha +5 em Força e Resistência a cada 5 níveis. Forma Completa: ganha +5 em Velocidade a cada 5 níveis."),
        ("Perfeição Bestial", "O Elemento será somado em Força, Resistência e Velocidade com +25 a cada 5 níveis ao ativar um Modo."),
        ("Dominância Animal", "Ao lutar contra outra Zoan com menos Elemento, dará x2 de Dano."),
        ("Despertar Zoan", "Durante os Modos, os atributos dobram."),
    ],
    "Zoan Ancestral": [
        ("Transformação Primitiva", "Elemento será adicionado em Força, Resistência e Velocidade com +2 a cada nível ao ativar um Modo."),
        ("Incremento Jurássico", "No Modo Híbrido, ganha +7 de Velocidade a cada 5 níveis. Na forma Completa, ganha +12 de Força e Resistência a cada 5 níveis."),
        ("Rugido Primitivo", "Um golpe que usa Vontade e causa Dano Sonoro. Contra Zoans Padrão, Minks e Homens-Peixes, causa +3 de Dano por nível."),
        ("Vigor Ancestral", "Os bônus dos Modos aumentam em +3 por nível."),
        ("Masterização Primitiva", "O Elemento será somado em Força, Resistência e Velocidade com +15 a cada 5 níveis ao ativar um Modo."),
        ("Instinto Ancestral", "Ao ficar com menos da metade da Vida, ganha +25 em Força, Resistência e Velocidade a cada 5 níveis."),
        ("Incremento Jurássico 2", "Forma Híbrida: ganha +10 em Força e Resistência a cada 5 níveis. Forma Completa: ganha +10 em Velocidade a cada 5 níveis."),
        ("Perfeição Primitiva", "O Elemento será somado em Força, Resistência e Velocidade com +30 a cada 5 níveis ao ativar um Modo."),
        ("Dominância Ancestral", "Ao lutar contra outra Zoan com menos Elemento, dará 2,5x de Dano."),
        ("Despertar Zoan Ancestral", "Durante os Modos, os atributos ganham 2,5x."),
    ],
    "Zoan Kaiju": [
        ("Transformação Kaiju", "Elemento será adicionado em Força, Resistência e Velocidade com +5 a cada nível ao ativar um Modo."),
        ("Incremento Titânico", "No Modo Híbrido, ganha +9 em Velocidade e +14 de Força e Resistência a cada 5 níveis. Na forma Completa, ganha +20 de Força e Resistência a cada 5 níveis."),
        ("Rugido Soberano", "Um golpe que usa Vontade e causa Dano Sonoro. Contra Zoans Padrão/Ancestrais, Minks e Homens-Peixes, causa +5 de Dano por nível."),
        ("Vigor Abismal", "Os bônus dos Modos aumentam em +5 por nível."),
        ("Masterização Kaiju", "O Elemento será somado em Força, Resistência e Velocidade com +20 a cada 5 níveis ao ativar um Modo."),
        ("Instinto Kaiju", "Ao ficar com menos da metade da Vida, ganha +30 em Força, Resistência e Velocidade a cada 5 níveis."),
        ("Incremento Titânico 2", "Forma Híbrida: ganha +15 de Força e Resistência a cada 5 níveis. Forma Completa: ganha +15 de Velocidade a cada 5 níveis."),
        ("Perfeição Kaiju", "O Elemento será somado em Força, Resistência e Velocidade com o dobro do valor ao ativar um Modo."),
        ("Dominância Titânica", "Ao lutar contra outra Zoan com menos Elemento, dará x3 de Dano."),
        ("Despertar Zoan Kaiju", "Durante os Modos, os atributos ganham x3."),
    ],
    "Zoan Mitológica": [
        ("Iluminação", "Ganha +3 de Dano por nível em Golpes Elementais."),
        ("Benção Divina", "No Modo Híbrido, ganha +7 em Elemento e Velocidade a cada 5 níveis. Na Forma Completa, ganha +7 em Força, Resistência e Elemento a cada 5 níveis."),
        ("Subjugação Celeste", "Se tiver mais Vontade que o Elemento de outra Zoan, desativará o Modo da Zoan inimiga por 2 turnos."),
        ("Incremento Divino", "Os bônus dos Modos aumentam em 5 por nível."),
        ("Dádiva dos Céus", "O Elemento será somado em Força, Resistência e Velocidade com +2 por nível ao ativar um Modo."),
        ("Força Divina", "Ao ficar com menos da metade da Vida, ganha +10 em Força, Resistência, Elemento e Velocidade a cada 5 níveis."),
        ("Masterização Divina", "Forma Híbrida: ganha +5 em Força, Elemento e Resistência a cada 5 níveis. Forma Completa: ganha +3 em Velocidade e Elemento a cada 5 níveis."),
        ("Transformação Mitológica", "O Elemento será somado em Força, Resistência e Velocidade com o dobro do valor ao ativar um Modo."),
        ("Soberania Divina", "Ao lutar contra outra Zoan com menos Elemento, dará x2,5 de Dano."),
        ("Despertar Zoan Mitológica", "Durante os Modos, os atributos ganham +3x."),
    ],
    "Paramecia — Criação de Substância": [
        ("Criar Barreira", "Permite criar barreiras resistentes para se defender de golpes. A Vida dessas barreiras é 1d20 para cada 10 de Elemento."),
        ("Criação Substancial Básica", "Cria um Arsenal Grau 4 utilizando seu Elemento no lugar de M.A."),
        ("Aumento Elemental", "Seus Golpes Elementais dão +1 de Dano por nível."),
        ("Fortificar Barreira", "Suas barreiras aumentam para 2d20 de Vida para cada 15 de Elemento."),
        ("Criação Substancial Intermediária", "Arsenais criados aumentam para Grau 2 utilizando seu Elemento no lugar de M.A."),
        ("Invocação Elemental", "Gastando uma Ação Tática, cria um familiar com sua substância. Ele terá metade do seu Elemento como Vida, Força, Resistência e Velocidade; o Acerto do familiar é o mesmo do usuário."),
        ("Ápice Defensivo", "Suas barreiras aumentam para 3d20 a cada 20 de Elemento e 1/4 do seu Elemento Total."),
        ("Evolução Elemental", "Ações envolvendo sua fruta ganham +1,5x."),
        ("Criação Substancial Máxima", "Arsenais criados aumentam para Grau Especial, utilizando seu Elemento no lugar de M.A."),
        ("Despertar Paramecia C.S.", "Cria um campo de 2d4 para cada 10 de Elemento, recebe bônus de 20 por 5 níveis no Dano de Golpes Elementais e possui Acerto Garantido dentro do Terreno."),
    ],
    "Paramecia — Modificação Corporal": [
        ("Incremento Corporal", "Consegue passar seu Elemento para outro atributo entre Força, Velocidade ou Resistência."),
        ("Expansão Corpo-Elemental", "Pode dividir seu Elemento entre 2 atributos ou enviar para apenas 1 com bônus de +1 por nível."),
        ("Aumento de Força", "Caso envie todo seu Elemento para Força, os Golpes se tornarão Grandes."),
        ("Aumento de Velocidade", "Caso mande todo seu Elemento para Velocidade, ganhará uma Ação Tática Extra."),
        ("Domínio Corporal", "Todo início de turno, tem uma Ação Extra para manusear seus Atributos."),
        ("Aumento de Resistência", "Caso mande todo o Elemento para Resistência, o Dano que passou da Resistência será cortado pela metade."),
        ("Masterização Corpo-Elemental", "Pode mandar o Elemento para 3 atributos diferentes; para 2 atributos, recebe +2 por nível de bônus; para 1 só, +3 por nível de bônus."),
        ("Manipulação Corporal Completa", "Caso mande Elemento para algum atributo neste turno, ações envolvendo esse atributo ganham bônus de +1,5x."),
        ("Ápice Corporal", "Ganha uma Ação Padrão Extra."),
        ("Despertar Paramecia M.C.", "Todo Elemento que atribuir para outro atributo é dobrado, além de poder adicionar as características de sua fruta no ambiente."),
    ],
    "Paramecia — Manipulação Ambiental": [
        ("Área de Alcance", "2d8 metros a cada 35 de Elemento; dentro desse campo, o dano de golpes elementais aumenta em +1 por nível."),
        ("Comando de Área", "Todos os golpes dentro da Área são considerados Espaciais."),
        ("Domínio de Força", "Dentro da Área, caso o golpe acerte alvos próximos de você, dá +10 de dano por 5 níveis."),
        ("Incremento Espacial", "O bônus de Espacial é 60."),
        ("Controle de Ambiente", "Espacial é usado como Dano e Acerto na Área."),
        ("Acerto de Área", "Recebe 1d20 a cada 125 de Elemento + Espacial."),
        ("Aumento de Área", "A área aumenta em 4d8 para cada 40 de Elemento e o bônus aumenta de +1 por nível para +2."),
        ("Ápice Espacial", "Dentro da Área, o bônus de Espacial aumenta para 120."),
        ("Masterização Espacial", "Gastando uma Ação Tática, pode fazer sua próxima Ação Padrão receber bônus de Liberação de Energia."),
        ("Despertar Paramecia M.A.", "Pode imbuir seu poder em objetos e, ao utilizar esse objeto, receberá x2 nas ações."),
    ],
}

FRUTAS_TIPOS = {
    "Logia": ["Logia"],
    "Zoan": ["Zoan Padrão", "Zoan Ancestral", "Zoan Kaiju", "Zoan Mitológica"],
    "Paramecia": ["Paramecia — Criação de Substância", "Paramecia — Modificação Corporal", "Paramecia — Manipulação Ambiental", "Paramecia Especial"],
}

# ===============================
# HABILIDADES DE ARMAS — LIVRO 1.4.0, PÁGINAS 22–23
# ===============================
# Estas habilidades só podem ser usadas com arsenais ofensivos.
# A regra do livro concede uma escolha a cada 7 níveis.
HABILIDADES_ARMAS_CATALOGO = [
    ("Parry", "Faz um Teste de M.A. contra um ataque; caso passe da DT do Ataque, apara totalmente o dano em troca de duas roladas em dano de durabilidade.", ""),
    ("Arremesso de Arma", "Ao arremessar sua arma, utiliza Força + Intelecto para acertar e causar dano. Para recuperar a arma, precisa de um teste de deslocamento e gastar sua Ação Tática.", ""),
    ("Arremesso Dinâmico", "Ao arremessar uma arma leve, o crítico diminui em 1, mas não arranca membro.", "Arma leve"),
    ("Necrose", "Se o alvo ficar com Sangramento por 4 turnos, também ficará com Veneno 2.", ""),
    ("Foco", "Em uma Ação de Movimento, pode escolher usar esta habilidade para dar +25 de Dano por grau da arma, porém gastará 2 testes de Durabilidade se errar.", ""),
    ("Golpe Certeiro", "Gastando uma rolagem de Durabilidade, o próximo golpe diminui o crítico para 19 e o alvo tem desvantagem no teste de Resistência do teste crítico.", ""),
    ("Alto Risco", "No próximo golpe, dará +50 de dano por grau da arma. Porém, se errar, gastará 3 testes de Durabilidade e precisará fazer teste de Força igual ao dano que daria para tirá-la do chão.", ""),
    ("Crítico Decadente", "Golpes corpo a corpo de armas pesadas têm o crítico 1 menor.", "Arma pesada"),
    ("Boa e velha betisie", "Se fosse tirar fracasso duas rolagens seguidas, poderá rerrolar uma vez.", ""),
    ("Golpe Bruto", "Requer metade do M.A. em Força para usar Armas Pesadas; ao cumprir esse requisito, também soma Força no cálculo de dano com a arma.", "Arma pesada; Força igual à metade do M.A."),
    ("Criar Vínculo", "Tendo vínculo com a arma, ganha +20 de bônus com ela a cada grau.", ""),
    ("Golpes Brutos", "Ao usar Ação Padrão completa, pode rolar um dado extra em ataques armados.", ""),
    ("Incremento de Força", "Com armas pesadas, soma metade da Força como Acerto.", "Arma pesada; exclusivo com os outros Incrementos"),
    ("Incremento de Velocidade", "Armas leves adicionam metade da Velocidade no Acerto.", "Arma leve; exclusivo com os outros Incrementos"),
    ("Incremento de Manuseio de Arsenal", "Com armas médias, metade do M.A. entra no Acerto.", "Arma média; exclusivo com os outros Incrementos"),
    ("Sangramento Profundo", "Ao obter sucesso no dado, causa Sangramento Grau 2 ao usar dano cortante.", "Dano cortante"),
    ("Golpe Cruel", "Se o dano fizer o alvo chegar à metade da vida, aplica Fraqueza 1 por 2 turnos.", ""),
    ("Perca Fantasma", "Se tirar crítico, mesmo sem arrancar membro, o alvo leva por 2 turnos a penalidade como se tivesse perdido o respectivo membro.", ""),
    ("Amante de Pecados", "Armas amaldiçoadas dão o dobro de dano, mas você recebe o requisito de Manuseio de Arsenal como dano direto em sua Vida.", "Arma amaldiçoada"),
    ("Projétil Mortal", "Armas com dano de projétil ganham +20 de dano por grau da arma.", "Arma de projétil"),
    ("Devorador de Almas", "Cure 1/4 da sua Vida ao matar com uma arma amaldiçoada.", "Arma amaldiçoada"),
    ("Golpe Limpo", "Armas leves dão dano dobrado se o inimigo estiver com menos da metade da Vida.", "Arma leve"),
    ("Mente Firmada", "Se tiver mais Inteligência que M.A., ganha +20 de dano e Acerto por grau da arma.", "Inteligência maior que M.A."),
    ("Impiedade", "A arma ganha +20 de dano por condição negativa inimiga.", ""),
    ("Colecionista", "Para cada arma em campo, ganha +20 de dano.", ""),
    ("Incremento de Acerto", "Armas de fogo somam metade do Acerto em dano.", "Arma de fogo; exclusivo com os outros Incrementos"),
    ("Arma Sob Medida", "Armas médias ganham +20 de dano por grau.", "Arma média"),
    ("Uga Buga", "Se sua Inteligência for zerada, armas com dano de impacto dão 5x mais dano. Nenhum outro atributo pode ser usado para Acerto.", "Dano de impacto; Inteligência zerada"),
    ("Precisão Absoluta", "Gasta a Ação Padrão para ganhar +2,5x no Acerto do próximo ataque.", ""),
    ("Regra das Ruas", "Golpes furtivos dão +15 de dano por condição negativa inimiga.", "Golpe furtivo"),
    ("Cachorro Morto", "Inimigos com menos da metade da Vida ficam com Fraqueza 1 por 2 turnos ao receber dano de impacto por armas; a condição dura 1 turno a mais para cada grau da arma.", "Dano de impacto"),
    ("Parry Shot", "Ao ser alvo de um ataque, pode gastar todas as balas da arma. Some Intelecto ao M.A. em um teste; caso o teste alcance 60% do dano que receberia, cancela o dano completo.", "Arma de fogo"),
    ("Chuva de Bala", "Quando a arma descarregar, pode tirar 1d2; se tirar 2, pode recarregar sem gastar Ação Tática.", "Arma de fogo"),
    ("Precisão", "Gastando a Ação Padrão, no próximo turno os dados 4 e 5 dessas armas são neutros, 13+ é Sucesso e 18+ é Crítico.", "Arma de fogo"),
    ("Disparo Rápido", "Ao usar esta habilidade, pode rolar 1d2; caso tire 2, realiza 2 ataques não nomeados neste turno.", "Arma de fogo"),
    ("Saque Rápido", "Rola 1d (quantidade de balas); cada número resulta em +2, aumentando em +2 para cada grau da arma, em um próximo ataque não nomeado.", "Arma de fogo"),
    ("Pipoco", "Pode rolar 1d (quantidade de tiros escolhidos pelo atirador) x10; o resultado se torna o bônus de dano e Acerto do ataque.", "Arma de fogo"),
    ("Franco Atirador", "Pode gastar a Ação Tática para ganhar +2x de Acerto; este Acerto específico não vai para o Dano.", "Arma de fogo"),
]

# Proficiências disponíveis no Livro de Regras 1.4.0 (página 5).
PROFICIENCIAS_CATALOGO = {
    "Nenhuma": "Nenhuma proficiência selecionada.",
    "Akuma no Mi": (
        "• Receba gratuitamente as duas primeiras habilidades de Fruta.\n\n"
        "• O custo em pontos para evoluir a Fruta é reduzido em 5."
    ),
    "Combate Corpo-a-Corpo": (
        "• As Faixas Branca e Cinza começam liberadas.\n\n"
        "• Receba gratuitamente 2 habilidades da Faixa Branca e 1 habilidade da Faixa Cinza."
    ),
    "Armas": (
        "• Comece com 1 habilidade de Incremento e mais 1 habilidade de Arma à sua escolha.\n\n"
        "• A durabilidade aumenta em 20 pontos por grau em qualquer arma empunhada.\n\n"
        "• Role 1 dado a menos de durabilidade."
    ),
}

# ===============================
# FUNÇÕES DE SALVAR/CARREGAR
# ===============================
def limpar_estado_editores(*prefixos):
    """Remove valores temporários de editores indexados após mudanças nas listas.

    Os índices das listas podem mudar após adicionar/remover itens. Sem limpar
    essas chaves, um widget antigo pode acabar associado a outro registro.
    """
    for chave in list(st.session_state.keys()):
        if any(str(chave).startswith(prefixo) for prefixo in prefixos):
            del st.session_state[chave]


def salvar_ficha(data):
    json_data = json.dumps(data, ensure_ascii=False, indent=4)
    st.download_button(
        label="💾 Baixar Ficha (.json)",
        data=json_data,
        file_name=f"Ficha_{data['nome'] or 'Personagem'}.json",
        mime="application/json",
    )

def carregar_ficha(upload):
    stringio = StringIO(upload.getvalue().decode("utf-8"))
    data = json.load(stringio)

    # Campos simples
    for campo in [
        "nome", "titulo", "afiliacao", "origem",
        "vida_maxima", "vida_atual",
        "proficiencias", "estilo_luta",
        "historia", "aparencia", "anotacoes"
    ]:
        if campo in data:
            st.session_state[campo] = data[campo]

    proficiencia_salva = st.session_state.get("proficiencias", "Nenhuma")
    if isinstance(proficiencia_salva, list):
        proficiencia_salva = proficiencia_salva[0] if proficiencia_salva else "Nenhuma"
    if proficiencia_salva not in PROFICIENCIAS_CATALOGO:
        # Compatibilidade com fichas antigas que guardavam texto livre.
        texto_antigo = str(proficiencia_salva).lower()
        if "arma" in texto_antigo or "atirador" in texto_antigo:
            proficiencia_salva = "Armas"
        elif "corpo" in texto_antigo or "marcial" in texto_antigo:
            proficiencia_salva = "Combate Corpo-a-Corpo"
        elif "akuma" in texto_antigo or "fruta" in texto_antigo:
            proficiencia_salva = "Akuma no Mi"
        else:
            proficiencia_salva = "Nenhuma"
    st.session_state["proficiencias"] = proficiencia_salva
    st.session_state["nivel_personagem"] = max(1, int(data.get("nivel_personagem", 1) or 1))

    if "imagem" in data and data["imagem"]:
        st.session_state["imagem_personagem"] = BytesIO(data["imagem"].encode("latin1"))

    # Raça
    st.session_state["raca"] = data.get("raca", "")
    st.session_state["versao"] = data.get("versao", "V1")
    st.session_state["raca_select"] = st.session_state["raca"]
    st.session_state["versao_raca_select"] = st.session_state["versao"]
    
    #Hibrido
    st.session_state["hibrido_raca_primaria"] = data.get(
    "hibrido_raca_primaria",
    ""
)

    st.session_state["hibrido_versao_primaria"] = data.get(
    "hibrido_versao_primaria",
    "V1"
)

    st.session_state["hibrido_raca_secundaria"] = data.get(
    "hibrido_raca_secundaria",
    ""
)

    st.session_state["hibrido_versao_secundaria"] = data.get(
    "hibrido_versao_secundaria",
    "V1"
)

    # Subatributos
    st.session_state["subatributos"] = data.get("subatributos", {
        "forca": 0,
        "intelecto": 0,
        "resistencia": 0,
        "velocidade": 0,
        "elemental": 0,
        "ma": 0,
        "vontade": 0
    })

    for k, v in st.session_state["subatributos"].items():
        st.session_state[f"sub_{k}"] = v

    # Haki
    st.session_state["haki_armamento"] = data.get("haki_armamento", "Nenhum")
    st.session_state["haki_observacao"] = data.get("haki_observacao", "Nenhum")
    st.session_state["haki_conquistador"] = data.get("haki_conquistador", "Nenhum")

    # Listas
    if "passivas" in data:
        st.session_state["passivas"] = data["passivas"].copy()

    if "habilidades" in data:
        st.session_state["habilidades"] = data["habilidades"].copy()
    
    if "ataques" in data:
        st.session_state["ataques"] = data["ataques"].copy()
    
    if "modos" in data:
        st.session_state["modos"] = data["modos"].copy()
    
    # Virtudes: mantém compatibilidade com fichas antigas
    virtudes_carregadas = data.get("virtudes", {})
    virtudes_padrao = criar_virtudes_padrao()
    virtudes_final = {}

    # Migra nomes antigos e mantém as escolhas já feitas nas fichas anteriores.
    for nome_antigo, nome_novo in ALIASES_VIRTUDES.items():
        if nome_antigo in virtudes_carregadas and nome_novo not in virtudes_carregadas:
            virtudes_carregadas[nome_novo] = virtudes_carregadas[nome_antigo]

    for nome, padrao in virtudes_padrao.items():
        carregada = virtudes_carregadas.get(nome, {})
        haki_salvo = carregada.get("haki", {})
        haki_final = {}
        for trilha in TRILHAS_HAKI:
            itens = haki_salvo.get(trilha, []) if isinstance(haki_salvo, dict) else []
            # Aceita somente identificadores/textos que ainda existam no catálogo.
            haki_final[trilha] = list(itens) if isinstance(itens, list) else []
        # Começa pelos padrões, mescla a ficha salva e normaliza somente
        # os campos conhecidos; assim campos futuros/extra não são descartados.
        virtude_mesclada = dict(padrao)
        if isinstance(carregada, dict):
            virtude_mesclada.update(carregada)
        virtude_mesclada["descricao"] = padrao["descricao"]
        virtude_mesclada["efeito"] = padrao["efeito"]
        virtude_mesclada["habilidades"] = list(virtude_mesclada.get("habilidades", []))
        virtude_mesclada["habilidades_catalogo"] = list(virtude_mesclada.get("habilidades_catalogo", []))
        virtude_mesclada["faixas"] = list(virtude_mesclada.get("faixas", []))
        virtude_mesclada["haki"] = haki_final
        virtudes_final[nome] = virtude_mesclada

    # Limpa o estado visual dos checkboxes ao trocar/carregar uma ficha,
    # para que as escolhas da ficha anterior não prevaleçam sobre o JSON.
    for chave_widget in list(st.session_state.keys()):
        if str(chave_widget).startswith(("sel_haki_", "catalogo_virtude_", "catalogo_haki_")):
            del st.session_state[chave_widget]

    st.session_state["virtudes"] = virtudes_final
    faixas_salvas = data.get("faixas_gerais", {})
    st.session_state["faixas_gerais"] = {
        nome: list(faixas_salvas.get(nome, [])) if isinstance(faixas_salvas, dict) else []
        for nome in FAIXAS_GERAIS_CATALOGO
    }
    virtude_salva = data.get("virtude_selecionada", "Ardiloso")
    virtude_salva = ALIASES_VIRTUDES.get(virtude_salva, virtude_salva)
    st.session_state["virtude_selecionada"] = (
        virtude_salva if virtude_salva in virtudes_final else "Ardiloso"
    )

    if "arsenal" in data:
        st.session_state["arsenal"] = data["arsenal"].copy()
    st.session_state["familiaridade_arma"] = data.get("familiaridade_arma", "Nenhuma")
    st.session_state["habilidades_armas"] = list(data.get("habilidades_armas", []))

    fruta_salva = data.get("fruta", {})
    st.session_state["fruta"] = {
        "nome": fruta_salva.get("nome", ""),
        "categoria": fruta_salva.get("categoria", "Logia"),
        "arvore": fruta_salva.get("arvore", "Logia"),
        "habilidades": fruta_salva.get("habilidades", {}).copy() if isinstance(fruta_salva.get("habilidades", {}), dict) else {},
    }
    for chave_widget in list(st.session_state.keys()):
        if str(chave_widget).startswith(("fruta_", "catalogo_fruta_", "add_fruta_", "remove_fruta_", "catalogo_habilidade_arma")):
            del st.session_state[chave_widget]
    return data


# ===============================
# INICIALIZAÇÃO DO SESSION STATE
# ===============================
chaves = [
    "nome", "titulo", "afiliacao", "origem",
    "raca", "versao",
    "vida_maxima", "vida_atual",
    "proficiencias", "estilo_luta",
    "historia", "aparencia", "anotacoes"
]

if "imagem_personagem" not in st.session_state:
    st.session_state["imagem_personagem"] = None

if "anotacoes" not in st.session_state:
    st.session_state["anotacoes"] = ""

if "raca" not in st.session_state:
    st.session_state["raca"] = ""

if "versao" not in st.session_state:
    st.session_state["versao"] = "V1"

if "subatributos" not in st.session_state:
    st.session_state["subatributos"] = {
        "forca": 0,
        "intelecto": 0,
        "resistencia": 0,
        "velocidade": 0,
        "elemental": 0,
        "ma": 0,
        "vontade": 0
    }

for key, default in {
    "passivas": [],
    "habilidades": [],
    "ataques": [],
    "modos": [],
    "arsenal": []
}.items():
    if key not in st.session_state:
        st.session_state[key] = default.copy()

# Inicializa/migra Virtudes apenas uma vez por sessão.
# Antes, este bloco reconstruía o dicionário inteiro em TODO rerun do Streamlit.
# Isso podia descartar campos adicionais e referências aninhadas durante edições.
if not st.session_state.get("_virtudes_migradas_v2", False):
    _virtudes_originais = st.session_state.get("virtudes")
    _virtudes_atualizadas = criar_virtudes_padrao()

    if isinstance(_virtudes_originais, dict):
        for _nome, _dados in _virtudes_originais.items():
            _nome_novo = ALIASES_VIRTUDES.get(_nome, _nome)
            if _nome_novo not in _virtudes_atualizadas or not isinstance(_dados, dict):
                continue

            # Preserva todos os campos já existentes, inclusive os que não
            # fazem parte do catálogo atual, em vez de copiar só alguns campos.
            _virtude_mesclada = dict(_virtudes_atualizadas[_nome_novo])
            _virtude_mesclada.update(_dados)
            _virtude_mesclada.setdefault("habilidades", [])
            _virtude_mesclada.setdefault("habilidades_catalogo", [])
            _virtude_mesclada.setdefault("faixas", [])
            _haki_salvo = _virtude_mesclada.get("haki", {})
            if not isinstance(_haki_salvo, dict):
                _haki_salvo = {}
            _virtude_mesclada["haki"] = {
                _trilha: list(_haki_salvo.get(_trilha, []))
                if isinstance(_haki_salvo.get(_trilha, []), (list, tuple)) else []
                for _trilha in TRILHAS_HAKI
            }
            _virtudes_atualizadas[_nome_novo] = _virtude_mesclada

    st.session_state["virtudes"] = _virtudes_atualizadas
    st.session_state["_virtudes_migradas_v2"] = True

st.session_state.setdefault("faixas_gerais", {nome: [] for nome in FAIXAS_GERAIS_CATALOGO})
st.session_state.setdefault("fruta", {"nome": "", "categoria": "Logia", "arvore": "Logia", "habilidades": {}})
st.session_state.setdefault("nivel_personagem", 1)
st.session_state.setdefault("habilidades_armas", [])
st.session_state.setdefault("familiaridade_arma", "Nenhuma")
st.session_state.setdefault("proficiencias", "Nenhuma")
st.session_state["fruta"].setdefault("habilidades", {})

if "virtude_selecionada" not in st.session_state:
    st.session_state["virtude_selecionada"] = "Ardiloso"

for haki in ["haki_armamento", "haki_observacao", "haki_conquistador"]:
    if haki not in st.session_state:
        st.session_state[haki] = "Nenhum"

if "vida_maxima" not in st.session_state or not isinstance(st.session_state["vida_maxima"], int):
    st.session_state["vida_maxima"] = 100

if "vida_atual" not in st.session_state or not isinstance(st.session_state["vida_atual"], int):
    st.session_state["vida_atual"] = 100


# ===============================
# SIDEBAR — GERENCIAR FICHA
# ===============================
st.sidebar.header("Gerenciar Ficha")
upload = st.sidebar.file_uploader("Carregar Ficha (.json)", type="json")

if upload is not None:
    # O Streamlit reexecuta o script a cada interação. Este hash impede
    # que a mesma ficha seja recarregada e sobrescreva as edições a cada rerun.
    hash_upload = hashlib.sha256(upload.getvalue()).hexdigest()

    if st.session_state.get("_ultima_ficha_carregada_hash") != hash_upload:
        try:
            carregar_ficha(upload)
            st.session_state["_ultima_ficha_carregada_hash"] = hash_upload
            st.sidebar.success("Ficha carregada com sucesso! Os campos foram atualizados.")
        except Exception as e:
            st.sidebar.error(f"Erro ao carregar ficha: {e}")


# ===============================
# PAINEL PRINCIPAL DA FICHA
# ===============================

colA, colB, colC = st.columns([1.2, 1.4, 1.4])

# IDENTIDADE
with colA:
    with st.container(border=True):
        st.subheader("Identidade")
        col_img, col_info = st.columns([1, 2])

        #Imagem
        with col_img:
            if st.session_state.get("imagem_personagem"):
                st.markdown('<div class="avatar-img">', unsafe_allow_html=True)
                st.image(st.session_state["imagem_personagem"], width=120)
                st.markdown('</div>', unsafe_allow_html=True)
            else:
                st.markdown("### 👤")
        
            if st.button("Imagem"):
                st.session_state["mostrar_upload"] = True
        
            if st.session_state.get("mostrar_upload"):
                imagem = st.file_uploader(
                    "",
                    type=["png", "jpg", "jpeg", "webp"],
                    key="upload_imagem"
                )
        
                if imagem:
                    st.session_state["imagem_personagem"] = imagem
                    st.session_state["mostrar_upload"] = False

        #Info
        with col_info:
            st.text_input("Nome", key="nome")
            st.text_input("Título", key="titulo")
            st.text_input("Afiliação", key="afiliacao")
            st.text_input("Origem", key="origem")
            st.number_input("Nível", min_value=1, step=1, key="nivel_personagem")

    with st.container(border=True):
        st.subheader("Proficiência")
        opcoes_proficiencia = list(PROFICIENCIAS_CATALOGO.keys())
        prof_atual = st.session_state.get("proficiencias", "Nenhuma")
        if prof_atual not in opcoes_proficiencia:
            prof_atual = "Nenhuma"
        st.selectbox(
            "Escolha sua proficiência",
            options=opcoes_proficiencia,
            index=opcoes_proficiencia.index(prof_atual),
            key="proficiencias"
        )
        st.info(PROFICIENCIAS_CATALOGO[st.session_state["proficiencias"]])

# ===============================
# RAÇAS
# ===============================
st.header("Raça")

racas = {
    "Humano": {
        "V1": "",
        "V2": "",
        "V3": "",
    },

    "Tribo (Braço/Perna Longos)": {
        "V1": "",
        "V2": "",
        "V3": "",
    },

    "Tontata": {
        "V1": "",
        "V2": "",
        "V3": "",
    },

    "Homem-Peixe": {
        "V1": "",
        "V2": "",
        "V3": "",
    },

    "Nativo do Céu": {
        "V1": "",
        "V2": "",
        "V3": "",
    },

    "Oni": {
        "V1": "",
        "V2": "",
        "V3": "",
    },

    "Sereiano": {
        "V1": "",
        "V2": "",
        "V3": "",
        "Fraqueza": ""
    },

    "Mink": {
        "V1": "",
        "V2": "",
        "V3": "+",
    },

    "Gigante": {
        "V1": "",
        "V2": "",
        "V3": "",
    },

    "Lunariano": {
        "V1": "",
        "V2": "",
        "V3": "",
    },

    "Bucaneiro": {
        "V1": "",
        "V2": "",
        "V3": "",
    },

    "Híbrido": {
        "V1": "",
        "V2": "",
        "V3": ""
    }
}

    
st.markdown("---")

with st.container(border=True):
    st.subheader("Raça")

    col1, col2 = st.columns(2)

    with col1:
        raca_keys = list(racas.keys())

        raca = st.selectbox(
            "Raça",
            raca_keys,
            index=raca_keys.index(st.session_state["raca"])
            if st.session_state.get("raca") in raca_keys
            else 0,
            key="raca_select"
        )

    with col2:
        versoes = ["V1", "V2", "V3"]

        versao = st.selectbox(
            "Versão da Raça",
            versoes,
            index=versoes.index(st.session_state["versao"])
            if st.session_state.get("versao") in versoes
            else 0,
            key="versao_raca_select"
        )

    
    st.session_state["raca"] = raca
    st.session_state["versao"] = versao

    # ===============================
    # HÍBRIDO
    # ===============================

    if raca == "Híbrido":
        racas_base = [r for r in racas.keys() if r != "Híbrido"]
    
        colH1, colH2 = st.columns(2)
    
        with colH1:
            raca1 = st.selectbox(
                "Raça Primária",
                racas_base,
                index=racas_base.index(
                    st.session_state.get(
                        "hibrido_raca_primaria",
                        racas_base[0]
                    )
                ) if st.session_state.get(
                    "hibrido_raca_primaria"
                ) in racas_base else 0,
                key="hibrido_raca_primaria"
            )
    
            versao1 = st.selectbox(
                "Versão da Raça Primária",
                ["V1", "V2"],
                index=["V1", "V2"].index(
                    st.session_state.get(
                        "hibrido_versao_primaria",
                        "V1"
                    )
                ),
                key="hibrido_versao_primaria"
            )
    
        with colH2:
            racas_secundarias = [
                r for r in racas_base if r != raca1
            ]
    
            raca2 = st.selectbox(
                "Raça Secundária",
                racas_secundarias,
                index=racas_secundarias.index(
                    st.session_state.get(
                        "hibrido_raca_secundaria",
                        racas_secundarias[0]
                    )
                ) if st.session_state.get(
                    "hibrido_raca_secundaria"
                ) in racas_secundarias else 0,
                key="hibrido_raca_secundaria"
            )
    
            versao2 = st.selectbox(
                "Versão da Raça Secundária",
                ["V1", "V2"],
                index=["V1", "V2"].index(
                    st.session_state.get(
                        "hibrido_versao_secundaria",
                        "V1"
                    )
                ),
                key="hibrido_versao_secundaria"
            )
    
        st.info(
            f"**Primária:** {raca1} ({versao1})\n\n"
            f"**Secundária:** {raca2} ({versao2})"
        )

#VIDA + SUBATRIBUTOS
with colB:
    with st.container(border=True):
        st.subheader("Vida")

        vida_maxima = st.number_input(
            "Vida Máxima",
            min_value=1,
            step=10,
            value=st.session_state.get("vida_maxima", 100),
            key="vida_maxima"
        )

        vida_atual = st.number_input(
            "Vida Atual",
            min_value=0,
            max_value=st.session_state["vida_maxima"],
            value=min(
                st.session_state.get("vida_atual", vida_maxima),
                st.session_state["vida_maxima"]
            ),
            key="vida_atual"
        )

    for k, v in st.session_state["subatributos"].items():
        if f"sub_{k}" not in st.session_state:
            st.session_state[f"sub_{k}"] = v
      
    with st.container(border=True):
        st.subheader("Subatributos")

        sa = st.session_state["subatributos"]
        c1, c2, c3 = st.columns(3)
        with c1:
            st.number_input("Força", min_value=0, step=1, key="sub_forca")
            st.number_input("Intelecto", min_value=0, step=1, key="sub_intelecto")
        with c2:
            st.number_input("Resistência", min_value=0, step=1, key="sub_resistencia")
            st.number_input("Velocidade", min_value=0, step=1, key="sub_velocidade")
        with c3:
            st.number_input("Elemento", min_value=0, step=1, key="sub_elemental")
            st.number_input("M.A", min_value=0, step=1, key="sub_ma")
            st.number_input("Vontade", min_value=0, step=1, key="sub_vontade")

if "sub_forca" in st.session_state:
    st.session_state["subatributos"]["forca"] = st.session_state["sub_forca"]

if "sub_intelecto" in st.session_state:
    st.session_state["subatributos"]["intelecto"] = st.session_state["sub_intelecto"]

if "sub_resistencia" in st.session_state:
    st.session_state["subatributos"]["resistencia"] = st.session_state["sub_resistencia"]

if "sub_velocidade" in st.session_state:
    st.session_state["subatributos"]["velocidade"] = st.session_state["sub_velocidade"]

if "sub_elemental" in st.session_state:
    st.session_state["subatributos"]["elemental"] = st.session_state["sub_elemental"]

if "sub_ma" in st.session_state:
    st.session_state["subatributos"]["ma"] = st.session_state["sub_ma"]

if "sub_vontade" in st.session_state:
    st.session_state["subatributos"]["vontade"] = st.session_state["sub_vontade"]

# HAKI
with colC:
    with st.container(border=True):
        st.subheader("Haki")
    
        st.selectbox(
            "Haki do Armamento",
            ["Nenhum", "V1", "V2", "V3", "V4", "V5"],
            key="haki_armamento"
        )
    
        st.selectbox(
            "Haki da Observação",
            ["Nenhum", "V1", "V2", "V3", "V4", "V5"],
            key="haki_observacao"
        )
    
        st.selectbox(
            "Haki do Conquistador/Rei",
            ["Nenhum", "V1", "V2", "V3", "V4", "V5"],
            key="haki_conquistador"
        )
        with st.container(border=True):
            st.subheader("Anotações")
    
            st.text_area(
                "Anotações de Combate / Observações",
                key="anotacoes",
                height=180
            )

#APTIDÕES
st.markdown("---")
st.header("Habilidades do Personagem")

tab_passivas, tab_habilidades, tab_ataques, tab_modos, tab_virtude, tab_faixas, tab_fruta, tab_habilidade_arma = st.tabs(
    ["Passivas", "Habilidades", "Ataques", "Modos", "Virtude", "Faixas", "Fruta", "Habilidade de Arma"]
)

# ===============================
# PASSIVAS
# ===============================

def adicionar_passiva():
    nome = st.session_state["nova_passiva_nome"]
    desc = st.session_state["nova_passiva_desc"]

    if nome.strip():
        st.session_state["passivas"].append({
            "nome": nome,
            "descricao": desc
        })
        limpar_estado_editores("edit_passiva_", "save_passiva_", "del_passiva_")
        st.session_state["nova_passiva_nome"] = ""
        st.session_state["nova_passiva_desc"] = ""

with tab_passivas:
    st.subheader("Passivas")

    with st.expander("➕ Nova Passiva"):
        st.text_input("Nome", key="nova_passiva_nome")
        st.text_area("Descrição", key="nova_passiva_desc", height=120)

        st.button("Adicionar Passiva", on_click=adicionar_passiva)

    for i, p in enumerate(st.session_state["passivas"]):
        with st.expander(p["nome"]):

            key_nome = f"edit_passiva_nome_{i}"
            key_desc = f"edit_passiva_desc_{i}"

            if key_nome not in st.session_state:
                st.session_state[key_nome] = p["nome"]

            if key_desc not in st.session_state:
                st.session_state[key_desc] = p["descricao"]

            st.text_input("Nome", key=key_nome)
            st.text_area("Descrição", key=key_desc, height=120)

            col1, col2 = st.columns(2)

            with col1:
                if st.button("💾 Salvar", key=f"save_passiva_{i}"):
                    st.session_state["passivas"][i] = {
                        "nome": st.session_state[key_nome],
                        "descricao": st.session_state[key_desc]
                    }
                    limpar_estado_editores("edit_passiva_", "save_passiva_", "del_passiva_")
                    st.rerun()

            with col2:
                if st.button("🗑 Remover", key=f"del_passiva_{i}"):
                    st.session_state["passivas"].pop(i)
                    limpar_estado_editores("edit_passiva_", "save_passiva_", "del_passiva_")
                    st.rerun()

# ===============================
# HABILIDADES
# ===============================

def adicionar_habilidade():
    nome = st.session_state["nova_hab_nome"]
    desc = st.session_state["nova_hab_desc"]

    if nome.strip():
        st.session_state["habilidades"].append({
            "nome": nome,
            "descricao": desc
        })
        limpar_estado_editores("edit_hab_", "save_hab_", "del_hab_")
        st.session_state["nova_hab_nome"] = ""
        st.session_state["nova_hab_desc"] = ""

with tab_habilidades:
    st.subheader("Habilidades")

    with st.expander("➕ Nova Habilidade"):
        st.text_input("Nome", key="nova_hab_nome")
        st.text_area("Descrição", key="nova_hab_desc", height=120)

        st.button("Adicionar Habilidade", on_click=adicionar_habilidade)

    for i, h in enumerate(st.session_state["habilidades"]):
        with st.expander(h["nome"]):

            key_nome = f"edit_hab_nome_{i}"
            key_desc = f"edit_hab_desc_{i}"

            if key_nome not in st.session_state:
                st.session_state[key_nome] = h["nome"]

            if key_desc not in st.session_state:
                st.session_state[key_desc] = h["descricao"]

            st.text_input("Nome", key=key_nome)
            st.text_area("Descrição", key=key_desc, height=120)

            col1, col2 = st.columns(2)

            with col1:
                if st.button("💾 Salvar", key=f"save_hab_{i}"):
                    st.session_state["habilidades"][i] = {
                        "nome": st.session_state[key_nome],
                        "descricao": st.session_state[key_desc]
                    }
                    limpar_estado_editores("edit_hab_", "save_hab_", "del_hab_")
                    st.rerun()

            with col2:
                if st.button("🗑 Remover", key=f"del_hab_{i}"):
                    st.session_state["habilidades"].pop(i)
                    limpar_estado_editores("edit_hab_", "save_hab_", "del_hab_")
                    st.rerun()
# ===============================
# ATAQUES
# ===============================

def adicionar_ataque():
    nome = st.session_state["novo_atk_nome"]
    bonus = st.session_state["novo_atk_bonus"]
    tipo = st.session_state["novo_atk_tipo"]
    desc = st.session_state["novo_atk_desc"]

    if nome.strip():
        st.session_state["ataques"].append({
            "nome": nome,
            "bonus": bonus,
            "tipo": tipo,
            "descricao": desc
        })
        limpar_estado_editores("edit_atk_", "save_atk_", "del_atk_")

        st.session_state["novo_atk_nome"] = ""
        st.session_state["novo_atk_bonus"] = ""
        st.session_state["novo_atk_tipo"] = ""
        st.session_state["novo_atk_desc"] = ""

with tab_ataques:
    st.subheader("Ataques")

    with st.expander("➕ Novo Ataque"):
        st.text_input("Nome", key="novo_atk_nome")
        st.text_input("Bônus", key="novo_atk_bonus")
        st.text_input("Tipo", key="novo_atk_tipo")
        st.text_area("Descrição", key="novo_atk_desc", height=120)

        st.button("Adicionar Ataque", on_click=adicionar_ataque)

    for i, a in enumerate(st.session_state["ataques"]):
        header = f"{a['nome']} | {a['bonus']} | {a['tipo']}"

        with st.expander(header):

            key_nome = f"edit_atk_nome_{i}"
            key_bonus = f"edit_atk_bonus_{i}"
            key_tipo = f"edit_atk_tipo_{i}"
            key_desc = f"edit_atk_desc_{i}"

            if key_nome not in st.session_state:
                st.session_state[key_nome] = a["nome"]

            if key_bonus not in st.session_state:
                st.session_state[key_bonus] = a["bonus"]

            if key_tipo not in st.session_state:
                st.session_state[key_tipo] = a["tipo"]

            if key_desc not in st.session_state:
                st.session_state[key_desc] = a["descricao"]

            st.text_input("Nome", key=key_nome)
            st.text_input("Bônus", key=key_bonus)
            st.text_input("Tipo", key=key_tipo)
            st.text_area("Descrição", key=key_desc, height=120)

            col1, col2 = st.columns(2)

            with col1:
                if st.button("💾 Salvar", key=f"save_atk_{i}"):
                    st.session_state["ataques"][i] = {
                        "nome": st.session_state[key_nome],
                        "bonus": st.session_state[key_bonus],
                        "tipo": st.session_state[key_tipo],
                        "descricao": st.session_state[key_desc]
                    }
                    limpar_estado_editores("edit_atk_", "save_atk_", "del_atk_")
                    st.rerun()

            with col2:
                if st.button("🗑 Remover", key=f"del_atk_{i}"):
                    st.session_state["ataques"].pop(i)
                    limpar_estado_editores("edit_atk_", "save_atk_", "del_atk_")
                    st.rerun()

# ===============================
# MODOS
# ===============================

def adicionar_modo():
    nome = st.session_state["novo_modo_nome"]
    cond = st.session_state["novo_modo_condicao"]
    efeito = st.session_state["novo_modo_efeito"]
    desc = st.session_state["novo_modo_desc"]

    if nome.strip():
        st.session_state["modos"].append({
            "nome": nome,
            "condicao": cond,
            "efeito": efeito,
            "descricao": desc
        })
        limpar_estado_editores("edit_modo_", "save_modo_", "del_modo_")

        st.session_state["novo_modo_nome"] = ""
        st.session_state["novo_modo_condicao"] = ""
        st.session_state["novo_modo_efeito"] = ""
        st.session_state["novo_modo_desc"] = ""
        
with tab_modos:
    st.subheader("Modos")

    with st.expander("➕ Novo Modo"):
        st.text_input("Nome", key="novo_modo_nome")
        st.text_input("Condição", key="novo_modo_condicao")
        st.text_input("Efeito / Bônus", key="novo_modo_efeito")
        st.text_area("Descrição", key="novo_modo_desc", height=120)

        st.button(
            "Adicionar Modo",
            key="btn_add_modo",
            on_click=adicionar_modo
        )

    for i, m in enumerate(st.session_state["modos"]):
        with st.expander(m["nome"]):

            key_nome = f"edit_modo_nome_{i}"
            key_cond = f"edit_modo_cond_{i}"
            key_efeito = f"edit_modo_efeito_{i}"
            key_desc = f"edit_modo_desc_{i}"
        
            if key_nome not in st.session_state:
                st.session_state[key_nome] = m["nome"]
        
            if key_cond not in st.session_state:
                st.session_state[key_cond] = m["condicao"]
        
            if key_efeito not in st.session_state:
                st.session_state[key_efeito] = m["efeito"]
        
            if key_desc not in st.session_state:
                st.session_state[key_desc] = m["descricao"]
        
            st.text_input("Nome", key=key_nome)
            st.text_input("Condição", key=key_cond)
            st.text_input("Efeito", key=key_efeito)
            st.text_area("Descrição", key=key_desc, height=120)
        
            col1, col2 = st.columns(2)
        
            with col1:
                if st.button("💾 Salvar", key=f"save_modo_{i}"):
                    st.session_state["modos"][i] = {
                        "nome": st.session_state[key_nome],
                        "condicao": st.session_state[key_cond],
                        "efeito": st.session_state[key_efeito],
                        "descricao": st.session_state[key_desc]
                    }
                    limpar_estado_editores("edit_modo_", "save_modo_", "del_modo_")
                    st.rerun()
        
            with col2:
                if st.button("🗑 Remover", key=f"del_modo_{i}"):
                    st.session_state["modos"].pop(i)
                    limpar_estado_editores("edit_modo_", "save_modo_", "del_modo_")
                    st.rerun()

    # ===============================
    # ARSENAL
    # ===============================

# ===============================
# VIRTUDE E TRILHAS DE HAKI
# ===============================
with tab_virtude:
    st.subheader("Virtude")
    nomes_virtudes = list(TEXTOS_VIRTUDES.keys())
    if st.session_state.get("virtude_selecionada") not in nomes_virtudes:
        st.session_state["virtude_selecionada"] = nomes_virtudes[0]

    st.selectbox("Escolher Virtude", options=nomes_virtudes, key="virtude_selecionada")
    virtude_atual = st.session_state["virtude_selecionada"]
    dados_virtude = st.session_state["virtudes"].setdefault(virtude_atual, criar_virtudes_padrao()[virtude_atual].copy())
    dados_virtude.setdefault("haki", {trilha: [] for trilha in TRILHAS_HAKI})

    st.markdown(f"### {virtude_atual}")
    st.write(TEXTOS_VIRTUDES[virtude_atual]["descricao"])
    st.markdown("**Efeito da Virtude**")
    st.info(TEXTOS_VIRTUDES[virtude_atual]["efeito"])
    st.divider()

    tab_armamento, tab_visao, tab_rei = st.tabs(["Armamento", "Visão", "Rei"])
    for tab_haki, chave_trilha in [(tab_armamento, "armamento"), (tab_visao, "visao"), (tab_rei, "rei")]:
        with tab_haki:
            st.markdown(f"#### Trilha do {TRILHAS_HAKI[chave_trilha]}")
            opcoes = HAKI_CATALOGO.get(virtude_atual, {}).get(chave_trilha, [])
            selecionadas = dados_virtude["haki"].setdefault(chave_trilha, [])

            # Mantém apenas IDs válidos do catálogo, sem apagar outras trilhas.
            ids_disponiveis = [f"{chave_trilha}_{idx}" for idx in range(1, len(opcoes) + 1)]
            selecionadas[:] = [hid for hid in selecionadas if hid in ids_disponiveis]

            if not opcoes:
                st.warning("Não há habilidades cadastradas para esta trilha.")
            else:
                disponiveis = [hid for hid in ids_disponiveis if hid not in selecionadas]
                if disponiveis:
                    def rotulo_habilidade(habilidade_id):
                        numero = int(habilidade_id.rsplit("_", 1)[1])
                        return f"Habilidade {numero} — {opcoes[numero - 1]}"

                    escolha = st.selectbox(
                        "Catálogo de habilidades disponíveis",
                        options=disponiveis,
                        index=None,
                        placeholder="Selecione uma habilidade para adicionar...",
                        format_func=rotulo_habilidade,
                        key=f"catalogo_haki_{virtude_atual}_{chave_trilha}"
                    )
                    if st.button("➕ Adicionar habilidade", key=f"add_haki_{virtude_atual}_{chave_trilha}", disabled=escolha is None):
                        if escolha and escolha not in selecionadas:
                            selecionadas.append(escolha)
                        st.rerun()
                else:
                    st.success("Todas as habilidades deste catálogo já foram adicionadas.")

                st.divider()
                st.markdown("**Habilidades escolhidas**")
                if not selecionadas:
                    st.caption("Nenhuma habilidade adicionada ainda. Use o catálogo acima para escolher.")
                else:
                    for habilidade_id in list(selecionadas):
                        numero = int(habilidade_id.rsplit("_", 1)[1])
                        with st.container(border=True):
                            col_texto, col_remover = st.columns([8, 1])
                            with col_texto:
                                st.markdown(f"**Habilidade {numero}**")
                                st.write(opcoes[numero - 1])
                            with col_remover:
                                st.write("")
                                if st.button("🗑️", key=f"remove_haki_{virtude_atual}_{chave_trilha}_{numero}", help="Remover habilidade"):
                                    selecionadas.remove(habilidade_id)
                                    st.rerun()
                st.caption(f"{len(selecionadas)} de {len(opcoes)} habilidades adicionadas nesta trilha.")

    # Catálogo de habilidades normais da Virtude (sem Faixas e sem Haki).
    st.divider()
    st.markdown("#### Habilidades da Virtude")
    catalogo_virtude = VIRTUDE_HABILIDADES_CATALOGO.get(virtude_atual, [])
    ids_catalogo = [f"virtude_{i}" for i in range(1, len(catalogo_virtude) + 1)]
    habilidades_catalogo_escolhidas = dados_virtude.setdefault("habilidades_catalogo", [])
    habilidades_catalogo_escolhidas[:] = [hid for hid in habilidades_catalogo_escolhidas if hid in ids_catalogo]

    if not catalogo_virtude:
        st.info("O Livro de Regras 1.4.0 não apresenta habilidades normais nesta Virtude; as opções listadas para ela são de Faixa e/ou Haki.")
    else:
        ids_disponiveis = [hid for hid in ids_catalogo if hid not in habilidades_catalogo_escolhidas]
        if ids_disponiveis:
            def rotulo_virtude_habilidade(habilidade_id):
                numero = int(habilidade_id.rsplit("_", 1)[1])
                nome_habilidade, _ = catalogo_virtude[numero - 1]
                return nome_habilidade

            escolha_virtude = st.selectbox(
                "Catálogo de habilidades disponíveis",
                options=ids_disponiveis,
                index=None,
                placeholder="Selecione uma habilidade para adicionar...",
                format_func=rotulo_virtude_habilidade,
                key=f"catalogo_virtude_{virtude_atual}"
            )
            if st.button("➕ Adicionar habilidade", key=f"add_virtude_catalogo_{virtude_atual}", disabled=escolha_virtude is None):
                if escolha_virtude and escolha_virtude not in habilidades_catalogo_escolhidas:
                    habilidades_catalogo_escolhidas.append(escolha_virtude)
                st.rerun()
        else:
            st.success("Todas as habilidades normais desta Virtude já foram adicionadas.")

        st.markdown("**Habilidades escolhidas**")
        if not habilidades_catalogo_escolhidas:
            st.caption("Nenhuma habilidade adicionada ainda. Use o catálogo acima para escolher.")
        else:
            for habilidade_id in list(habilidades_catalogo_escolhidas):
                numero = int(habilidade_id.rsplit("_", 1)[1])
                nome_habilidade, descricao_habilidade = catalogo_virtude[numero - 1]
                with st.container(border=True):
                    col_texto, col_remover = st.columns([8, 1])
                    with col_texto:
                        st.markdown(f"**{nome_habilidade}**")
                        st.write(descricao_habilidade)
                    with col_remover:
                        st.write("")
                        if st.button("🗑️", key=f"remove_virtude_catalogo_{virtude_atual}_{numero}", help="Remover habilidade"):
                            habilidades_catalogo_escolhidas.remove(habilidade_id)
                            st.rerun()
        st.caption(f"{len(habilidades_catalogo_escolhidas)} de {len(catalogo_virtude)} habilidades normais adicionadas.")

    # Faixas específicas da Virtude selecionada.
    st.divider()
    st.markdown("#### Faixas da Virtude")
    catalogo_faixas_virtude = FAIXAS_VIRTUDE_CATALOGO.get(virtude_atual, [])
    faixas_escolhidas = dados_virtude.setdefault("faixas", [])
    ids_faixa_virtude = [f"faixa_virtude_{i}" for i in range(1, len(catalogo_faixas_virtude) + 1)]
    faixas_escolhidas[:] = [hid for hid in faixas_escolhidas if hid in ids_faixa_virtude]
    if not catalogo_faixas_virtude:
        st.info("Não há habilidades de Faixa específicas cadastradas para esta Virtude.")
    else:
        disponiveis_faixa = [hid for hid in ids_faixa_virtude if hid not in faixas_escolhidas]
        def rotulo_faixa_virtude(habilidade_id):
            numero = int(habilidade_id.rsplit("_", 1)[1])
            faixa, nome, _ = catalogo_faixas_virtude[numero - 1]
            return f"{nome} — {faixa}"
        if disponiveis_faixa:
            escolha_faixa_virtude = st.selectbox(
                "Adicionar habilidade de Faixa da Virtude",
                options=disponiveis_faixa,
                index=None,
                placeholder="Selecione uma habilidade...",
                format_func=rotulo_faixa_virtude,
                key=f"catalogo_faixa_virtude_{virtude_atual}"
            )
            if st.button("➕ Adicionar habilidade de Faixa", key=f"add_faixa_virtude_{virtude_atual}", disabled=escolha_faixa_virtude is None):
                if escolha_faixa_virtude and escolha_faixa_virtude not in faixas_escolhidas:
                    faixas_escolhidas.append(escolha_faixa_virtude)
                st.rerun()
        else:
            st.success("Todas as habilidades de Faixa desta Virtude já foram adicionadas.")
        st.markdown("**Habilidades de Faixa escolhidas**")
        if not faixas_escolhidas:
            st.caption("Nenhuma habilidade de Faixa adicionada ainda.")
        for habilidade_id in list(faixas_escolhidas):
            numero = int(habilidade_id.rsplit("_", 1)[1])
            faixa, nome, descricao = catalogo_faixas_virtude[numero - 1]
            with st.container(border=True):
                col_txt, col_del = st.columns([8, 1])
                with col_txt:
                    st.markdown(f"**{nome}** · {faixa}")
                    st.write(descricao)
                with col_del:
                    st.write("")
                    if st.button("🗑️", key=f"remove_faixa_virtude_{virtude_atual}_{numero}", help="Remover habilidade"):
                        faixas_escolhidas.remove(habilidade_id)
                        st.rerun()
        st.caption(f"{len(faixas_escolhidas)} de {len(catalogo_faixas_virtude)} habilidades de Faixa adicionadas.")


# ===============================
# FAIXAS GERAIS (ESTILO DE LUTA)
# ===============================
with tab_faixas:
    st.subheader("Faixas — Estilo de Luta")
    st.caption("Catálogo geral de técnicas de Faixa do Livro de Regras 1.4.0. As habilidades específicas de cada Virtude ficam na aba Virtude.")
    faixas_personagem = st.session_state.setdefault("faixas_gerais", {nome: [] for nome in FAIXAS_GERAIS_CATALOGO})
    faixa_atual = st.selectbox("Faixa", options=list(FAIXAS_GERAIS_CATALOGO.keys()), key="faixa_geral_selecionada")
    dados_faixa = FAIXAS_GERAIS_CATALOGO[faixa_atual]
    st.info(f"**{faixa_atual}** · {dados_faixa['slots']} slots\n\n**Requisito:** {dados_faixa['requisito']}")
    escolhidas_gerais = faixas_personagem.setdefault(faixa_atual, [])
    catalogo_geral = dados_faixa["habilidades"]
    ids_gerais = [f"geral_{i}" for i in range(1, len(catalogo_geral) + 1)]
    escolhidas_gerais[:] = [hid for hid in escolhidas_gerais if hid in ids_gerais]
    disponiveis_gerais = [hid for hid in ids_gerais if hid not in escolhidas_gerais]
    def rotulo_faixa_geral(habilidade_id):
        numero = int(habilidade_id.rsplit("_", 1)[1])
        return catalogo_geral[numero - 1][0]
    if len(escolhidas_gerais) >= dados_faixa["slots"]:
        st.warning(f"Limite de {dados_faixa['slots']} slots atingido nesta Faixa.")
    elif disponiveis_gerais:
        escolha_geral = st.selectbox(
            "Adicionar técnica",
            options=disponiveis_gerais,
            index=None,
            placeholder="Selecione uma técnica disponível...",
            format_func=rotulo_faixa_geral,
            key=f"catalogo_faixa_geral_{faixa_atual}"
        )
        if st.button("➕ Adicionar técnica", key=f"add_faixa_geral_{faixa_atual}", disabled=escolha_geral is None):
            if escolha_geral and escolha_geral not in escolhidas_gerais:
                escolhidas_gerais.append(escolha_geral)
            st.rerun()
    else:
        st.success("Todas as técnicas desta Faixa já foram adicionadas.")
    st.markdown("**Técnicas escolhidas**")
    if not escolhidas_gerais:
        st.caption("Nenhuma técnica adicionada nesta Faixa.")
    for habilidade_id in list(escolhidas_gerais):
        numero = int(habilidade_id.rsplit("_", 1)[1])
        nome, descricao, requisito = catalogo_geral[numero - 1]
        with st.container(border=True):
            col_txt, col_del = st.columns([8, 1])
            with col_txt:
                st.markdown(f"**{nome}**")
                st.write(descricao)
                if requisito:
                    st.caption(f"Requisito: {requisito}")
            with col_del:
                st.write("")
                if st.button("🗑️", key=f"remove_faixa_geral_{faixa_atual}_{numero}", help="Remover técnica"):
                    escolhidas_gerais.remove(habilidade_id)
                    st.rerun()
    st.caption(f"{len(escolhidas_gerais)} de {dados_faixa['slots']} slots ocupados nesta Faixa (catálogo: {len(catalogo_geral)} técnicas).")


def _render_fruta_tree(st, fruta_dados, arvore, elemento_atual):
    catalogo = FRUTAS_CATALOGO.get(arvore, [])
    if not catalogo:
        st.warning("Esta árvore não possui habilidades próprias cadastradas; consulte as árvores Paramecia disponíveis.")
        return

    habilidades_escolhidas = fruta_dados.setdefault("habilidades", {}).setdefault(arvore, [])
    ids = [f"fruta_{i}" for i in range(1, len(catalogo) + 1)]
    habilidades_escolhidas[:] = [hid for hid in habilidades_escolhidas if hid in ids]

    # O livro concede as duas primeiras habilidades gratuitamente (p. 6).
    # A progressão da árvore libera novas opções a cada 25 pontos de Elemento;
    # a primeira habilidade já faz parte da fruta por padrão (p. 15).
    quantidade_liberada = min(len(catalogo), 2 + (elemento_atual // 25))
    ids_liberados = ids[:quantidade_liberada]

    # A primeira habilidade é recebida por padrão ao iniciar uma árvore.
    if not habilidades_escolhidas:
        habilidades_escolhidas.append(ids[0])
    ids_disponiveis = [hid for hid in ids_liberados if hid not in habilidades_escolhidas]

    st.markdown(f"#### {arvore}")
    st.caption(f"Elemento atual: {elemento_atual} · {quantidade_liberada} de {len(catalogo)} habilidades liberadas nesta árvore.")
    st.caption("As duas primeiras habilidades são gratuitas conforme a regra de Aptidões. Novas habilidades são liberadas pela evolução de Elemento.")

    if ids_disponiveis:
        def rotulo_fruta(habilidade_id):
            numero = int(habilidade_id.rsplit("_", 1)[1])
            return catalogo[numero - 1][0]
        escolha = st.selectbox(
            "Adicionar habilidade da fruta",
            options=ids_disponiveis,
            index=None,
            placeholder="Selecione uma habilidade liberada...",
            format_func=rotulo_fruta,
            key=f"catalogo_fruta_{arvore}"
        )
        if st.button("➕ Adicionar habilidade", key=f"add_fruta_{arvore}", disabled=escolha is None):
            if escolha and escolha not in habilidades_escolhidas:
                habilidades_escolhidas.append(escolha)
            st.rerun()
    elif len(habilidades_escolhidas) >= quantidade_liberada:
        st.info("Todas as habilidades atualmente liberadas já foram adicionadas.")

    st.markdown("**Habilidades escolhidas**")
    if not habilidades_escolhidas:
        st.caption("Nenhuma habilidade adicionada.")
    for habilidade_id in list(habilidades_escolhidas):
        numero = int(habilidade_id.rsplit("_", 1)[1])
        nome, descricao = catalogo[numero - 1]
        with st.container(border=True):
            col_texto, col_remover = st.columns([8, 1])
            with col_texto:
                st.markdown(f"**{nome}**")
                st.write(descricao)
                if numero <= 2:
                    st.caption("Habilidade inicial/gratuita")
            with col_remover:
                st.write("")
                if st.button("🗑️", key=f"remove_fruta_{arvore}_{numero}", help="Remover habilidade"):
                    habilidades_escolhidas.remove(habilidade_id)
                    st.rerun()
    st.caption(f"{len(habilidades_escolhidas)} habilidade(s) selecionada(s) nesta árvore.")



# ===============================
# FRUTA — ÁRVORES DE HABILIDADES
# ===============================
with tab_fruta:
    st.subheader("Akuma no Mi")
    st.caption("Árvores e habilidades cadastradas conforme as páginas 15 a 18 do Livro de Regras 1.4.0.")

    fruta_dados = st.session_state.setdefault("fruta", {"nome": "", "categoria": "Logia", "arvore": "Logia", "habilidades": {}})
    fruta_dados.setdefault("habilidades", {})
    if "fruta_nome" not in st.session_state:
        st.session_state["fruta_nome"] = fruta_dados.get("nome", "")
    fruta_dados["nome"] = st.text_input("Nome da Fruta", key="fruta_nome")

    categorias_fruta = list(FRUTAS_TIPOS.keys())
    categoria_atual = fruta_dados.get("categoria", "Logia")
    if categoria_atual not in categorias_fruta:
        categoria_atual = "Logia"
    categoria_atual = st.selectbox(
        "Categoria da Fruta",
        categorias_fruta,
        index=categorias_fruta.index(categoria_atual),
        key="fruta_categoria"
    )
    fruta_dados["categoria"] = categoria_atual

    if categoria_atual == "Logia":
        st.info("**Efeito Logia:** não recebe dano de golpes sem Haki. O campo e os bônus elementais evoluem conforme as habilidades da árvore.")
    elif categoria_atual == "Zoan":
        st.info("Zoans permitem assumir dois novos modos: Forma Híbrida e Forma Completa. Os bônus variam conforme o tipo de Zoan escolhido.")
    elif categoria_atual == "Paramecia":
        st.info("Paramecias podem criar substâncias, modificar a estrutura corporal ou manipular o ambiente. A Paramecia Especial pode seguir características de outras Paramecias.")

    elemento_atual = int(st.session_state.get("sub_elemental", st.session_state.get("subatributos", {}).get("elemental", 0)) or 0)
    arvores_disponiveis = FRUTAS_TIPOS[categoria_atual]
    arvore_atual = fruta_dados.get("arvore", arvores_disponiveis[0])
    if arvore_atual not in arvores_disponiveis:
        arvore_atual = arvores_disponiveis[0]
        fruta_dados["arvore"] = arvore_atual

    # As árvores aparecem como sub-abas. Para Zoan e Paramecia, o jogador
    # escolhe qual caminho corresponde à fruta do personagem.
    if categoria_atual == "Logia":
        aba_logia = st.tabs(["Árvore Logia"])[0]
        with aba_logia:
            _render_fruta_tree(st, fruta_dados, "Logia", elemento_atual)
    elif categoria_atual == "Zoan":
        abas_zoan = st.tabs(["Padrão", "Ancestral", "Kaiju", "Mitológica"])
        for aba, arvore in zip(abas_zoan, arvores_disponiveis):
            with aba:
                if fruta_dados.get("arvore") == arvore:
                    _render_fruta_tree(st, fruta_dados, arvore, elemento_atual)
                else:
                    st.info(f"Árvore selecionada atualmente: **{fruta_dados.get('arvore')}**.")
                    if st.button(f"Usar árvore {arvore}", key=f"selecionar_fruta_{arvore}"):
                        fruta_dados["arvore"] = arvore
                        st.rerun()
    else:
        nomes_abas_paramecia = ["Criação de Substância", "Modificação Corporal", "Manipulação Ambiental", "Especial"]
        abas_paramecia = st.tabs(nomes_abas_paramecia)
        for aba, arvore in zip(abas_paramecia, arvores_disponiveis):
            with aba:
                if arvore == "Paramecia Especial":
                    if fruta_dados.get("arvore") != arvore:
                        st.info(f"Árvore selecionada atualmente: **{fruta_dados.get('arvore')}**.")
                        if st.button("Usar Paramecia Especial", key="selecionar_fruta_paramecia_especial"):
                            fruta_dados["arvore"] = arvore
                            st.rerun()
                    else:
                        st.info("A Paramecia Especial pode enquadrar-se nas características das outras Paramecias e escolher habilidades de qualquer uma delas, seguindo os requisitos e a ordem.")
                        arvores_especiais = arvores_disponiveis[:3]
                        subabas_especiais = st.tabs(["Criação", "Corporal", "Ambiental"])
                        for subaba, arvore_especial in zip(subabas_especiais, arvores_especiais):
                            with subaba:
                                _render_fruta_tree(st, fruta_dados, arvore_especial, elemento_atual)
                elif fruta_dados.get("arvore") == arvore:
                    _render_fruta_tree(st, fruta_dados, arvore, elemento_atual)
                else:
                    st.info(f"Árvore selecionada atualmente: **{fruta_dados.get('arvore')}**.")
                    if st.button(f"Usar {arvore}", key=f"selecionar_fruta_{arvore}"):
                        fruta_dados["arvore"] = arvore
                        st.rerun()


GRAUS_ARSENAL = {
    5: {"bonus": 15, "ma": 0, "durabilidade": 5, "dano_durabilidade": "1d4"},
    4: {"bonus": 25, "ma": 10, "durabilidade": 20, "dano_durabilidade": "2d4"},
    3: {"bonus": 35, "ma": 30, "durabilidade": 30, "dano_durabilidade": "2d6"},
    2: {"bonus": 50, "ma": 50, "durabilidade": 75, "dano_durabilidade": "2d12"},
    1: {"bonus": 100, "ma": 100, "durabilidade": 125, "dano_durabilidade": "3d12"},
    "Especial": {"bonus": 200, "ma": 150, "durabilidade": 200, "dano_durabilidade": "3d20"},
}

TIPOS_ARSENAL = ["Leve", "Pesada (Grande)", "Média", "Fogo", "Suporte"]
TIPOS_FAMILIARIDADE = ["Nenhuma", "Leve", "Pesada (Grande)", "Média", "Fogo"]

# ===============================
# HABILIDADES DE ARMAS
# ===============================
with tab_habilidade_arma:
    st.subheader("Habilidades de Armas")
    st.caption("Conforme as páginas 22 e 23 do Livro de Regras 1.4.0. Estas habilidades só podem ser usadas com arsenais ofensivos.")

    nivel = int(st.session_state.get("nivel_personagem", 1))
    proficiencia_armas = st.session_state.get("proficiencias") == "Armas"
    # A proficiência concede duas escolhas iniciais; depois, uma nova a cada 7 níveis.
    limite_habilidades = (2 if proficiencia_armas else 0) + (nivel // 7)
    escolhidas = st.session_state.setdefault("habilidades_armas", [])
    ids_validos = [f"arma_{i}" for i in range(1, len(HABILIDADES_ARMAS_CATALOGO) + 1)]
    escolhidas[:] = [hid for hid in escolhidas if hid in ids_validos]

    regra_extra = " Inclui as 2 escolhas iniciais da proficiência em Armas." if proficiencia_armas else ""
    st.info(f"Pelo nível atual, você pode escolher **{limite_habilidades} habilidade(s)** de arma. Uma nova escolha é liberada a cada 7 níveis.{regra_extra}")
    if proficiencia_armas and len(escolhidas) < 2:
        st.caption("A proficiência exige que a primeira escolha seja um Incremento e a segunda seja outra habilidade de Arma.")
    st.caption("As habilidades selecionadas são do personagem e podem ser usadas com qualquer Arsenal Ofensivo compatível com os requisitos de cada habilidade.")

    grupo_incremento = {"Incremento de Força", "Incremento de Velocidade", "Incremento de Manuseio de Arsenal", "Incremento de Acerto"}
    incremento_escolhido = any(
        HABILIDADES_ARMAS_CATALOGO[int(hid.rsplit("_", 1)[1]) - 1][0] in grupo_incremento
        for hid in escolhidas
    )
    disponiveis = [hid for hid in ids_validos if hid not in escolhidas]
    if proficiencia_armas and len(escolhidas) == 0:
        # A primeira escolha gratuita da proficiência precisa ser um Incremento.
        disponiveis = [hid for hid in disponiveis if HABILIDADES_ARMAS_CATALOGO[int(hid.rsplit("_", 1)[1]) - 1][0] in grupo_incremento]
    elif proficiencia_armas and len(escolhidas) == 1 and incremento_escolhido:
        # A segunda escolha gratuita precisa ser outra habilidade, não um segundo Incremento.
        disponiveis = [hid for hid in disponiveis if HABILIDADES_ARMAS_CATALOGO[int(hid.rsplit("_", 1)[1]) - 1][0] not in grupo_incremento]
    if len(escolhidas) >= limite_habilidades:
        st.warning("Você atingiu o limite de habilidades de arma para o nível atual.")
    elif disponiveis:
        def rotulo_habilidade_arma(habilidade_id):
            numero = int(habilidade_id.rsplit("_", 1)[1])
            nome, _, _ = HABILIDADES_ARMAS_CATALOGO[numero - 1]
            return nome

        escolha_arma = st.selectbox(
            "Catálogo de Habilidades de Armas",
            options=disponiveis,
            index=None,
            placeholder="Selecione uma habilidade...",
            format_func=rotulo_habilidade_arma,
            key="catalogo_habilidade_arma"
        )
        if st.button("➕ Adicionar habilidade de arma", disabled=escolha_arma is None, key="add_habilidade_arma"):
            if escolha_arma and escolha_arma not in escolhidas:
                numero_escolha = int(escolha_arma.rsplit("_", 1)[1])
                nome_escolha = HABILIDADES_ARMAS_CATALOGO[numero_escolha - 1][0]
                if nome_escolha in grupo_incremento and any(
                    HABILIDADES_ARMAS_CATALOGO[int(hid.rsplit("_", 1)[1]) - 1][0] in grupo_incremento for hid in escolhidas
                ):
                    st.error("Você já escolheu uma habilidade da categoria Incremento; o livro impede escolher outra.")
                else:
                    escolhidas.append(escolha_arma)
                    st.rerun()

    st.markdown("**Habilidades escolhidas**")
    if not escolhidas:
        st.caption("Nenhuma habilidade de arma selecionada.")
    for habilidade_id in list(escolhidas):
        numero = int(habilidade_id.rsplit("_", 1)[1])
        nome, descricao, requisito = HABILIDADES_ARMAS_CATALOGO[numero - 1]
        with st.container(border=True):
            col_texto, col_remover = st.columns([8, 1])
            with col_texto:
                st.markdown(f"**{nome}**")
                st.write(descricao)
                if requisito:
                    st.caption(f"Requisito/compatibilidade: {requisito}")
            with col_remover:
                st.write("")
                if st.button("🗑️", key=f"remove_habilidade_arma_{numero}", help="Remover habilidade"):
                    escolhidas.remove(habilidade_id)
                    st.rerun()
    st.caption(f"{len(escolhidas)} de {limite_habilidades} escolhas utilizadas · {len(HABILIDADES_ARMAS_CATALOGO)} habilidades no catálogo.")


def calcular_bonus_haki_durabilidade():
    # O bônus do Armamento (p. 9) é somado à Vontade do personagem.
    valores_haki_armamento = {
        "Nenhum": 0, "V1": 15, "V2": 30,
        "V3": 45, "V4": 60, "V5": 75
    }
    haki_atual = st.session_state.get("haki_armamento", "Nenhum")
    bonus_haki = valores_haki_armamento.get(haki_atual, 0)

    # Sem Haki do Armamento, a Vontade não concede bônus de Durabilidade.
    if haki_atual == "Nenhum" or bonus_haki == 0:
        return 0

    vontade = st.session_state.get(
        "sub_vontade",
        st.session_state.get("subatributos", {}).get("vontade", 0)
    )
    try:
        vontade = int(vontade or 0)
    except (TypeError, ValueError):
        vontade = 0
    return bonus_haki + vontade


def calcular_arsenal(grau, amaldicoada=False, tipo="Média", projetil=False):
    dados = GRAUS_ARSENAL[grau]
    bonus = dados["bonus"]
    ma = dados["ma"]

    # Durabilidade recebe o valor do Haki do Armamento + Vontade.
    bonus_haki_e_vontade = calcular_bonus_haki_durabilidade()
    durabilidade = dados["durabilidade"] + bonus_haki_e_vontade

    if amaldicoada:
        # Regra do livro: apenas Grau 2 ou superior pode ser amaldiçoado.
        bonus += 50
        durabilidade += 50
        nivel_grau = 5 if grau == "Especial" else int(grau)
        ma += 25 * nivel_grau

    if tipo == "Leve":
        durabilidade = int(durabilidade * 0.75)
    elif tipo == "Pesada (Grande)":
        durabilidade = int(durabilidade * 1.25)
    elif tipo == "Suporte":
        durabilidade *= 3

    if projetil:
        durabilidade = int(durabilidade / 2)

    if st.session_state.get("proficiencias") == "Armas":
        # A proficiência acrescenta 20 pontos de durabilidade por grau de arma.
        nivel_grau = 1 if grau == "Especial" else (6 - int(grau))
        durabilidade += 20 * nivel_grau

    return bonus, ma, max(1, durabilidade), dados["dano_durabilidade"]


def add_arsenal():
    nome = st.session_state.get("novo_arsenal_nome", "").strip()
    tipo = st.session_state.get("novo_arsenal_tipo", "Média")
    grau = st.session_state.get("novo_arsenal_grau", 4)
    amaldicoada = st.session_state.get("novo_arsenal_amaldicoada", False)
    despertada = st.session_state.get("novo_arsenal_despertada", False)
    habilidade = st.session_state.get("novo_arsenal_habilidade", "")
    descricao = st.session_state.get("novo_arsenal_desc", "")
    projetil = st.session_state.get("novo_arsenal_projetil", False)
    municao = st.session_state.get("novo_arsenal_municao", 0)
    if not nome:
        return
    if amaldicoada and (grau == 5 or grau == 4 or grau == 3):
        st.session_state["erro_novo_arsenal"] = "Armas amaldiçoadas precisam ser de Grau 2 ou superior."
        return

    bonus, ma, dur_max, dano_dur = calcular_arsenal(grau, amaldicoada, tipo, projetil)
    st.session_state["arsenal"].append({
        "nome": nome, "tipo": tipo, "grau": grau, "bonus": bonus,
        "ma_requerido": ma, "amaldicoada": amaldicoada,
        "despertada": despertada if grau == 1 else False,
        "habilidade_despertada": habilidade if despertada else "",
        "descricao": descricao, "durabilidade_maxima": dur_max,
        "durabilidade_atual": dur_max, "dano_durabilidade": dano_dur,
        "projetil": projetil, "municao": municao,
    })
    limpar_estado_editores("edit_arsenal_", "save_arsenal_", "del_arsenal_")
    for chave, valor in {
        "novo_arsenal_nome": "", "novo_arsenal_desc": "",
        "novo_arsenal_amaldicoada": False, "novo_arsenal_despertada": False,
        "novo_arsenal_habilidade": "", "novo_arsenal_projetil": False,
        "novo_arsenal_municao": 0,
    }.items():
        st.session_state[chave] = valor
    st.rerun()


st.markdown("---")
st.header("Arsenal")

with st.container(border=True):
    st.subheader("Familiaridade de Arma")
    st.selectbox("Tipo de arma familiar", TIPOS_FAMILIARIDADE, key="familiaridade_arma")
    if st.session_state["familiaridade_arma"] != "Nenhuma":
        bonus_familiaridade = int(st.session_state.get("nivel_personagem", 1)) * 5
        st.info(f"Com armas deste tipo: metade dos Slots para evoluir o grau e +{bonus_familiaridade} de Acerto e Dano no nível atual.")
    else:
        st.caption("Escolha um tipo com o qual o personagem tenha familiaridade por história.")

with st.container(border=True):
    st.subheader("Equipamentos de Combate")
    with st.expander("➕ Novo Arsenal", expanded=True):
        st.text_input("Nome do Arsenal", key="novo_arsenal_nome")
        st.selectbox("Tipo de Arsenal", TIPOS_ARSENAL, key="novo_arsenal_tipo")
        st.selectbox("Grau do Arsenal", [5, 4, 3, 2, 1, "Especial"], format_func=lambda g: f"Grau {g}", key="novo_arsenal_grau")
        st.checkbox("Arma amaldiçoada", key="novo_arsenal_amaldicoada", help="Somente Grau 2 ou superior: +50 de bônus, +50 de durabilidade e +25 de M.A. por grau.")
        st.checkbox("Arma de longa distância / dano de projétil (durabilidade pela metade)", key="novo_arsenal_projetil")
        st.caption(f"Haki do Armamento + Vontade acrescentam +{calcular_bonus_haki_durabilidade()} à durabilidade.")
        if st.session_state.get("novo_arsenal_tipo") == "Fogo":
            st.number_input("Munição atual", min_value=0, step=1, key="novo_arsenal_municao")
            st.caption("Armas de fogo dependem de munição e exigem Ação Tática para recarregar.")
        if st.session_state.get("novo_arsenal_grau") == 1:
            st.checkbox("Grau 1 Despertado", key="novo_arsenal_despertada")
            if st.session_state.get("novo_arsenal_despertada"):
                st.text_area("Habilidade Despertada do Arsenal", height=100, key="novo_arsenal_habilidade")
        bonus, ma, dur_max, dano_dur = calcular_arsenal(
            st.session_state.get("novo_arsenal_grau", 4),
            st.session_state.get("novo_arsenal_amaldicoada", False),
            st.session_state.get("novo_arsenal_tipo", "Média"),
            st.session_state.get("novo_arsenal_projetil", False),
        )
        st.markdown(f"**Bônus:** +{bonus}  |  **M.A. requerido:** {ma}  |  **Durabilidade:** {dur_max}  |  **Dano à durabilidade:** {dano_dur}")
        if st.session_state.get("erro_novo_arsenal"):
            st.error(st.session_state.pop("erro_novo_arsenal"))
        st.text_area("Descrição Geral", height=120, key="novo_arsenal_desc")
        st.button("Adicionar Arsenal", on_click=add_arsenal)

if st.session_state["arsenal"]:
    st.subheader("Arsenais Equipados")
    for i, a in enumerate(st.session_state["arsenal"]):
        # Migração transparente de arsenais criados em versões anteriores.
        a.setdefault("tipo", "Média")
        a.setdefault("projetil", False)
        a.setdefault("municao", 0)
        a.setdefault("durabilidade_maxima", GRAUS_ARSENAL.get(a.get("grau", 4), GRAUS_ARSENAL[4])["durabilidade"])
        a.setdefault("durabilidade_atual", a["durabilidade_maxima"])
        a.setdefault("dano_durabilidade", GRAUS_ARSENAL.get(a.get("grau", 4), GRAUS_ARSENAL[4])["dano_durabilidade"])

        prefixo = f"edit_arsenal_{i}_"
        campos = {
            "nome": a.get("nome", ""), "tipo": a.get("tipo", "Média"),
            "grau": a.get("grau", 4), "amaldicoada": a.get("amaldicoada", False),
            "despertada": a.get("despertada", False),
            "habilidade": a.get("habilidade_despertada", ""),
            "descricao": a.get("descricao", ""), "projetil": a.get("projetil", False),
            "dur_atual": a.get("durabilidade_atual", a.get("durabilidade_maxima", 20)),
            "municao": a.get("municao", 0),
        }
        for campo, valor in campos.items():
            st.session_state.setdefault(prefixo + campo, valor)

        with st.expander(f"{a.get('nome', 'Arsenal')} | Grau {a.get('grau', 4)}"):
            st.text_input("Nome", key=prefixo + "nome")
            st.selectbox("Tipo", TIPOS_ARSENAL, key=prefixo + "tipo")
            st.selectbox("Grau", [5, 4, 3, 2, 1, "Especial"], key=prefixo + "grau")
            st.checkbox("Amaldiçoada", key=prefixo + "amaldicoada")
            st.checkbox("Longa distância / projétil", key=prefixo + "projetil")
            st.caption(f"Haki do Armamento + Vontade acrescentam +{calcular_bonus_haki_durabilidade()} à durabilidade.")
            if st.session_state[prefixo + "tipo"] == "Fogo":
                st.number_input("Munição atual", min_value=0, step=1, key=prefixo + "municao")
            if st.session_state[prefixo + "grau"] == 1:
                st.checkbox("Despertada", key=prefixo + "despertada")
                if st.session_state[prefixo + "despertada"]:
                    st.text_area("Habilidade Despertada", key=prefixo + "habilidade", height=100)
            bonus, ma, dur_max, dano_dur = calcular_arsenal(
                st.session_state[prefixo + "grau"], st.session_state[prefixo + "amaldicoada"],
                st.session_state[prefixo + "tipo"], st.session_state[prefixo + "projetil"])
            st.markdown(f"**Bônus:** +{bonus} | **M.A.:** {ma} | **Durabilidade máxima calculada:** {dur_max} | **Dano por uso:** {dano_dur}")
            st.number_input("Durabilidade atual", min_value=0, max_value=max(1, dur_max), step=1, key=prefixo + "dur_atual")
            if st.session_state[prefixo + "tipo"] == "Fogo":
                st.caption("Lembre-se: recarregar armas de fogo consome uma Ação Tática.")
            st.text_area("Descrição", key=prefixo + "descricao", height=100)
            c1, c2 = st.columns(2)
            with c1:
                if st.button("💾 Salvar", key=f"save_arsenal_{i}"):
                    if st.session_state[prefixo + "amaldicoada"] and st.session_state[prefixo + "grau"] in (5, 4, 3):
                        st.error("Armas amaldiçoadas precisam ser de Grau 2 ou superior.")
                    else:
                        st.session_state["arsenal"][i] = {
                            "nome": st.session_state[prefixo + "nome"],
                            "tipo": st.session_state[prefixo + "tipo"],
                            "grau": st.session_state[prefixo + "grau"],
                            "bonus": bonus, "ma_requerido": ma,
                            "amaldicoada": st.session_state[prefixo + "amaldicoada"],
                            "despertada": st.session_state[prefixo + "despertada"] if st.session_state[prefixo + "grau"] == 1 else False,
                            "habilidade_despertada": st.session_state[prefixo + "habilidade"] if st.session_state[prefixo + "despertada"] else "",
                            "descricao": st.session_state[prefixo + "descricao"],
                            "projetil": st.session_state[prefixo + "projetil"],
                            "durabilidade_maxima": dur_max,
                            "durabilidade_atual": min(st.session_state[prefixo + "dur_atual"], dur_max),
                            "dano_durabilidade": dano_dur,
                            "municao": st.session_state[prefixo + "municao"],
                        }
                        limpar_estado_editores("edit_arsenal_", "save_arsenal_", "del_arsenal_")
                        st.rerun()
            with c2:
                if st.button("🗑 Remover", key=f"del_arsenal_{i}"):
                    st.session_state["arsenal"].pop(i)
                    limpar_estado_editores("edit_arsenal_", "save_arsenal_", "del_arsenal_")
                    st.rerun()

# ===============================
# PROFICIÊNCIAS, ESTILO
# ===============================


st.header("Estilo de Luta")
st.text_area(
    "Estilo de Luta",
    key="estilo_luta",
    placeholder="Descreva o estilo de luta do personagem..."
)

# ===============================
# HISTÓRIA E APARÊNCIA
# ===============================

st.header("História e Aparência")

with st.container(border=True):
    st.text_area(
    "História",
    key="historia",
    height=220
)
    
    st.text_area(
    "Aparência",
    key="aparencia",
    height=150
)

# ===============================
# SALVAR FICHA
# ===============================
sa = st.session_state["subatributos"]

sa["forca"] = st.session_state.get("sub_forca", sa["forca"])
sa["intelecto"] = st.session_state.get("sub_intelecto", sa["intelecto"])
sa["resistencia"] = st.session_state.get("sub_resistencia", sa["resistencia"])
sa["velocidade"] = st.session_state.get("sub_velocidade", sa["velocidade"])
sa["elemental"] = st.session_state.get("sub_elemental", sa["elemental"])
sa["ma"] = st.session_state.get("sub_ma", sa["ma"])
sa["vontade"] = st.session_state.get("sub_vontade", sa["vontade"])

ficha_data = {
    "nome": st.session_state["nome"],
    "titulo": st.session_state["titulo"],
    "afiliacao": st.session_state["afiliacao"],
    "origem": st.session_state["origem"],
    "imagem": None,
    
    "raca": st.session_state["raca"],
    "versao": st.session_state["versao"],
    
    "hibrido_raca_primaria": st.session_state.get(
        "hibrido_raca_primaria",
        ""
    ),

    "hibrido_versao_primaria": st.session_state.get(
        "hibrido_versao_primaria",
        "V1"
    ),

"hibrido_raca_secundaria": st.session_state.get(
    "hibrido_raca_secundaria",
    ""
),

"hibrido_versao_secundaria": st.session_state.get(
    "hibrido_versao_secundaria",
    "V1"
),
    
    "vida_maxima": st.session_state["vida_maxima"],
    "vida_atual": st.session_state["vida_atual"],
    "subatributos": st.session_state["subatributos"],
    
    "haki_armamento": st.session_state["haki_armamento"],
    "haki_observacao": st.session_state["haki_observacao"],
    "haki_conquistador": st.session_state["haki_conquistador"],
    "anotacoes": st.session_state["anotacoes"],

    "proficiencias": st.session_state["proficiencias"],
    "estilo_luta": st.session_state["estilo_luta"],

    "historia": st.session_state["historia"],
    "aparencia": st.session_state["aparencia"],

    "passivas": st.session_state["passivas"],
    "habilidades": st.session_state["habilidades"],
    "ataques": st.session_state["ataques"],
    "modos": st.session_state["modos"],
    "virtude_selecionada": st.session_state["virtude_selecionada"],
    "virtudes": st.session_state["virtudes"],
    "faixas_gerais": st.session_state.get("faixas_gerais", {}),
    "fruta": st.session_state.get("fruta", {"nome": "", "categoria": "Logia", "arvore": "Logia", "habilidades": {}}),

    "nivel_personagem": st.session_state.get("nivel_personagem", 1),
    "habilidades_armas": st.session_state.get("habilidades_armas", []),
    "arsenal": st.session_state["arsenal"],
    "familiaridade_arma": st.session_state.get("familiaridade_arma", "Nenhuma")
}

if st.session_state.get("imagem_personagem"):
    ficha_data["imagem"] = st.session_state["imagem_personagem"].getvalue().decode("latin1")


st.markdown("---")
salvar_ficha(ficha_data)
st.caption("Versão 5.0 — Ficha Interativa de Personagem | OnePica RPG")
