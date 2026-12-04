import swift
from File file
where file.getRelativePath().matches("%.swift") and file.getNumberOfLinesOfCode() > 0
select file.getRelativePath(), file.getNumberOfLinesOfCode(), count(CompilerError error | error.getFile() = file)
