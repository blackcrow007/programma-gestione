# Protein Business Manager

Protein Business Manager è una semplice applicazione desktop per Windows 10 che consente di gestire prodotti proteici, magazzino, vendite e personale in completa modalità offline. I dati sono memorizzati in un file SQLite locale (`data.db`). L'interfaccia è costruita con Tkinter e include grafici integrati tramite Matplotlib.

## Requisiti
- Windows 10
- [Python 3.10+ per Windows](https://www.python.org/downloads/windows/)

## Installazione di Python su Windows 10
1. Scarica l'installer dal sito ufficiale di Python.
2. Esegui l'installer e assicurati di selezionare **Add Python to PATH**.
3. Completa l'installazione seguendo la procedura guidata.

## Creazione di un ambiente virtuale (opzionale)
Apri il prompt dei comandi e posizionati nella cartella del progetto:

```bash
python -m venv .venv
.venv\Scripts\activate
```

Per uscire dall'ambiente virtuale:
```bash
deactivate
```

## Installazione delle dipendenze
Con l'ambiente attivo (se usato) installa le dipendenze richieste:

```bash
pip install -r requirements.txt
```

## Avvio dell'applicazione

```bash
python main.py
```

Alla prima esecuzione verrà creato automaticamente il database `data.db` insieme ad alcuni dati di esempio.

## Esportazione dati
Dal menu **File > Esporta dati** o **Export > Esporta tutto** è possibile generare i file CSV all'interno della cartella `exports/`.
