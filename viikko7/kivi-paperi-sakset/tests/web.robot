*** Settings ***
Documentation     HTTP-level Robot Framework tests for the existing web app.
Library           WebTestServer.py
Library           RequestsLibrary
Suite Setup       Start Web Server
Suite Teardown    Stop Web Server
Test Setup        Create HTTP Session
Test Teardown     Delete HTTP Session

*** Test Cases ***
Etusivu näyttää uuden pelin
    ${response}=    GET On Session    game    /
    Status Should Be    200    ${response}
    Should Contain    ${response.text}    Kivi, paperi<br>vai sakset?
    Should Contain    ${response.text}    Ensimmäinen kierros odottaa
    Should Contain    ${response.text}    0 kierrosta

Pelaaminen lisää kierroksen ja tuloksen historiaan
    &{form}=    Create Dictionary    siirto=k
    ${response}=    POST On Session    game    /play    data=${form}
    Status Should Be    200    ${response}
    Should Contain    ${response.text}    Kierros 1
    Should Contain    ${response.text}    Sinä valitsit
    Should Match Regexp    ${response.text}    Sinä voitit!|Tietokone voitti!|Tasapeli!
    Should Contain    ${response.text}    1 kierrosta

Virheellinen siirto ei lisää kierrosta
    &{form}=    Create Dictionary    siirto=x
    ${response}=    POST On Session    game    /play    data=${form}
    Should Contain    ${response.text}    Valitse kivi, paperi tai sakset.
    Should Contain    ${response.text}    Ensimmäinen kierros odottaa
    Should Contain    ${response.text}    0 kierrosta

Uusi peli vaihtaa vaikeustason ja nollaa tilanteen
    &{move}=    Create Dictionary    siirto=p
    ${played}=    POST On Session    game    /play    data=${move}
    Should Contain    ${played.text}    Kierros 1
    &{mode}=    Create Dictionary    vaikeus=parannettu
    ${response}=    POST On Session    game    /new    data=${mode}
    Should Contain    ${response.text}    Parannettu tekoäly
    Should Contain    ${response.text}    Uusi peli alkoi!
    Should Contain    ${response.text}    Ensimmäinen kierros odottaa
    Should Contain    ${response.text}    0 kierrosta

Uusi peli sallii satunnaisen tekoälyn
    &{mode}=    Create Dictionary    vaikeus=satunnainen
    ${response}=    POST On Session    game    /new    data=${mode}
    Should Contain    ${response.text}    Satunnainen tekoäly
    Should Contain    ${response.text}    value="satunnainen" selected

Satunnainen tekoäly valitsee sallitun siirron
    &{mode}=    Create Dictionary    vaikeus=satunnainen
    ${new_game}=    POST On Session    game    /new    data=${mode}
    &{move}=    Create Dictionary    siirto=k
    ${response}=    POST On Session    game    /play    data=${move}
    Should Contain    ${response.text}    Satunnainen tekoäly valitsi
    Should Contain    ${response.text}    Kierros 1
    Should Contain    ${response.text}    1 kierrosta

Kolmen voiton jälkeen peli päättyy eikä lisäkierroksia hyväksytä
    ${initial}=    GET On Session    game    /
    ${session}=    Evaluate    $initial.cookies.get("peli")
    Set Game Score    ${session}    3    0
    ${finished}=    GET On Session    game    /
    Should Contain    ${finished.text}    Sinä voitit pelin!
    Should Contain    ${finished.text}    Peli päättyi
    Should Not Contain    ${finished.text}    class='moves'
    &{form}=    Create Dictionary    siirto=k
    ${posted}=    POST On Session    game    /play    data=${form}
    Should Contain    ${posted.text}    0 kierrosta
    Should Not Contain    ${posted.text}    Kierros 1

Peli päättyy vasta kun voittoja on vähintään kolme ja johto on kaksi
    ${initial}=    GET On Session    game    /
    ${session}=    Evaluate    $initial.cookies.get("peli")
    Pelin Pitäisi Jatkua Tuloksella    ${session}    2    0
    Pelin Pitäisi Jatkua Tuloksella    ${session}    3    2
    Pelin Pitäisi Jatkua Tuloksella    ${session}    3    3
    Pelin Pitäisi Jatkua Tuloksella    ${session}    4    3
    Pelin Pitäisi Jatkua Tuloksella    ${session}    2    3
    Pelin Pitäisi Päättyä Tuloksella    ${session}    3    1
    Pelin Pitäisi Päättyä Tuloksella    ${session}    4    2
    Pelin Pitäisi Päättyä Tuloksella    ${session}    1    3
    Pelin Pitäisi Päättyä Tuloksella    ${session}    3    5

Eri selaimilla on erilliset pelit
    ${url}=    Get Web Server URL
    Create Session    other    ${url}
    ${first}=    GET On Session    game    /
    ${second}=    GET On Session    other    /
    &{form}=    Create Dictionary    siirto=s
    ${played}=    POST On Session    game    /play    data=${form}
    Should Contain    ${played.text}    1 kierrosta
    ${untouched}=    GET On Session    other    /
    Should Contain    ${untouched.text}    Ensimmäinen kierros odottaa
    Should Contain    ${untouched.text}    0 kierrosta
    Delete All Sessions

*** Keywords ***
Create HTTP Session
    ${url}=    Get Web Server URL
    Create Session    game    ${url}

Delete HTTP Session
    Delete All Sessions

Pelin Pitäisi Jatkua Tuloksella
    [Arguments]    ${session}    ${player}    ${computer}
    Set Game Score    ${session}    ${player}    ${computer}
    ${response}=    GET On Session    game    /
    Should Not Contain    ${response.text}    Peli päättyi
    Should Contain    ${response.text}    class='moves'

Pelin Pitäisi Päättyä Tuloksella
    [Arguments]    ${session}    ${player}    ${computer}
    Set Game Score    ${session}    ${player}    ${computer}
    ${response}=    GET On Session    game    /
    Should Contain    ${response.text}    Peli päättyi
    Should Not Contain    ${response.text}    class='moves'