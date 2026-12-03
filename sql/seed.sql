-- Deterministic ids: identity columns follow VALUES order, starting at 1.
-- Each note body contains one distinctive word used by the lesson 5 golden set.

INSERT INTO customers (name, email, company) VALUES
    ('Ada Lovelace', 'ada@analytical.example', 'Analytical Engines'),
    ('Grace Hopper', 'grace@navy.example', 'Navy Computing'),
    ('Alan Turing', 'alan@bletchley.example', 'Bletchley Park'),
    ('Katherine Johnson', 'katherine@nasa.example', 'NASA Langley');

INSERT INTO deals (customer_id, title, amount, stage) VALUES
    (1, 'Compiler pilot', 12000, 'qualified'),
    (1, 'Annual platform', 48000, 'proposal'),
    (2, 'COBOL migration', 30000, 'won'),
    (3, 'Cryptanalysis workshop', 8000, 'lead'),
    (4, 'Trajectory module', 27000, 'proposal'),
    (4, 'Legacy support', 5000, 'lost');

INSERT INTO notes (customer_id, deal_id, body) VALUES
    (1, 1, 'Ada wants the compiler pilot to start in March. The success metric is a build under 4 minutes.'),
    (1, 2, 'Analytical Engines will prepay the annual platform if they receive a 15 percent discount.'),
    (2, 3, 'The COBOL migration went live in November. Grace confirmed zero data loss at cutover.'),
    (3, 4, 'Alan asked whether the workshop includes threat modeling and key rotation.'),
    (4, 5, 'The trajectory module must run offline and pass the historical regression suite.'),
    (4, 6, 'Legacy support was lost because NASA Langley chose an internal renewal instead.'),
    (2, NULL, 'Grace prefers email and wants a security whitepaper before procurement.'),
    (3, 4, 'Alan set a hard budget cap of 10000 USD for the workshop.'),
    (1, NULL, 'Ada''s procurement contact is Miriam Chen.'),
    (2, NULL, 'Navy Computing requires SOC 2 Type II before the statement of work.'),
    (3, NULL, 'The workshop must be a single day in London and not a webinar.'),
    (4, NULL, 'Trajectory data must stay in Frankfurt.'),
    (1, 1, 'The compiler pilot covers the embedded team of 12 engineers.'),
    (2, 3, 'Grace asked for a rollback plan that restores the batch window in 30 minutes.'),
    (3, 4, 'Alan wants labs on the Enigma and on modern envelope encryption.'),
    (4, 5, 'Katherine will champion the deal if the February demo succeeds.'),
    (1, 2, 'Legal review at Analytical Engines takes three weeks after the security questionnaire.'),
    (2, 3, 'The won COBOL deal is billed annually in arrears, net 45.'),
    (3, NULL, 'Alan forbade session recordings of the workshop.'),
    (4, 5, 'The regression fixture is named Mercury and has 240 cases.');
