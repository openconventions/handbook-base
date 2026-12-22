+++
rule = "DEP-3"
+++

Renovate läuft selbst betrieben, stündlich, als GitHub-App der Organisation, die nur in deren
Repositorys installiert ist; jeder Lauf bekommt ein Token, das eine Stunde gilt. Image, Version und
Konfiguration liegen im Repository des Hosts, der es betreibt, der private Schlüssel der App nur im
Secret Store dieses Hosts. Ein KI-Agent in einem anderen Repository ändert an diesem Betrieb nichts;
Wünsche gehen an den, der den Host betreibt. Auch ein gehosteter Dienst erfüllt die Regel.
