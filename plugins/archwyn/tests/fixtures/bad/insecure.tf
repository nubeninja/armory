provider "aws" { region = "eu-west-1" }
resource "aws_security_group" "x" {
  ingress { from_port = 22
    to_port = 22
    protocol = "tcp"
    cidr_blocks = ["0.0.0.0/0"] }
}
resource "aws_db_instance" "d" { publicly_accessible = true
  storage_encrypted = false
  password = "SuperSecret123" }
module "m" { source = "git::https://github.com/x/y.git" }
