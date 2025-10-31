ALTER TABLE ResponsableControlProduccion
ADD CONSTRAINT fk_responsable_departamento
FOREIGN KEY (departamentoId)
REFERENCES Departamentos(id);