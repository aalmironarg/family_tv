from random import Random

# Respuestas breves para tres botones de TV. La clave queda en el servidor.
BANCO = {
(1,'reading'):[
('My cat sleeps all day and plays at night. When does it play?', 'At night','At noon','At breakfast'),
('My ball is under the bed. Where is it?', 'Under the bed','On the bed','In a box'),
('A duck swims past a dog. Which animal is swimming?', 'The duck','The dog','A cat')],
(1,'writing'):[
('I ___ seven years old.', 'am','are','is'),
('Put the words in order. can / jump / I', 'I can jump.','I jump can.','Can jump I.'),
('Choose the correct sentence.', 'It is red.','it is red.','It is red')],
(2,'reading'):[
('The museum opens at ten. We arrived at nine and waited. Why?', 'Too early','Too late','No money'),
('I lent my cousin a novel. She returned it with a note. What does it refer to?', 'The novel','The note','My cousin'),
('Our team moved practice indoors because the field was flooded. What changed?', 'The location','The players','The sport')],
(2,'writing'):[
('We stayed inside ___ it was raining. Give the reason.', 'because','although','unless'),
('Yesterday we ___ to the library.', 'went','goed','go'),
('Did you ___ the film?', 'see','saw','seen')],
(3,'reading'):[
('More pupils cycled after bike racks were installed. Bus fares rose too. What else could explain the change?', 'Travel cost','New teachers','Shorter lessons'),
('Perfect timing, she muttered as the last train disappeared. Which tone fits?', 'Sarcastic','Grateful','Excited'),
('A survey of chess club members concludes all pupils prefer chess. What is the main flaw?', 'Biased sample','No topic','No answers'),
('A park was promised by May. In June the only new feature was a sign announcing it. What is implied?', 'Slow progress','Cancellation','Early opening'),
('Most volunteers enjoyed the event, yet few offered to run it again. What does yet signal?', 'Contrast','Cause','Sequence')],
(3,'writing'):[
('Choose a formal greeting for an email to the school principal.', 'Dear Principal,','Hey there!','See you!'),
('The trial was small. ___, we should interpret the results with caution. Show consequence.', 'Therefore','Meanwhile','In contrast'),
('___ it was late, we continued. Express contrast.', 'Although','Despite','Because'),
('Rewrite in the passive. The storm damaged the roof. The roof ___ by the storm.', 'was damaged','damaged','has damaged'),
('If I had left earlier, I ___ caught the train. Use the third conditional.', 'would have','will have','would')],
}

class Ficha:
    def __init__(self,tipo,nivel,semilla):
        azar=Random(semilla)
        texto,buena,b,c=azar.choice(BANCO[nivel,tipo])
        opciones=[buena,b,c]
        azar.shuffle(opciones)
        self.buena=buena
        self.datos=dict(tipo=tipo,nivel=nivel,consigna=texto,opciones=dict(zip('ABC',opciones)))

    def publica(self):
        return self.datos

    def corregir(self,opcion):
        ok=self.datos['opciones'][opcion]==self.buena
        pista='Find the clue in the text.' if self.datos['tipo']=='reading' else 'Check grammar, punctuation and tone.'
        return dict(correcta=ok,pista=None if ok else pista)

generar=Ficha
