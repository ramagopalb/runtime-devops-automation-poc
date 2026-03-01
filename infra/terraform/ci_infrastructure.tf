# Terraform configuration for CI runner infrastructure on AWS
# Provisions EC2 instances for CI pipeline execution

terraform {
  required_version = ">= 1.5"
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 5.0"
    }
  }
}

provider "aws" {
  region = var.aws_region
}

variable "aws_region" {
  description = "AWS region for CI infrastructure"
  type        = string
  default     = "eu-west-2" # London
}

variable "instance_type" {
  description = "EC2 instance type for CI runners"
  type        = string
  default     = "t3.medium"
}

variable "runner_count" {
  description = "Number of CI runner instances"
  type        = number
  default     = 2
}

variable "project_name" {
  description = "Project name for resource tagging"
  type        = string
  default     = "runtime-devops-poc"
}

# VPC for CI runners
resource "aws_vpc" "ci_vpc" {
  cidr_block           = "10.0.0.0/16"
  enable_dns_hostnames = true
  enable_dns_support   = true

  tags = {
    Name    = "${var.project_name}-vpc"
    Project = var.project_name
  }
}

resource "aws_subnet" "ci_subnet" {
  vpc_id                  = aws_vpc.ci_vpc.id
  cidr_block              = "10.0.1.0/24"
  availability_zone       = "${var.aws_region}a"
  map_public_ip_on_launch = true

  tags = {
    Name    = "${var.project_name}-subnet"
    Project = var.project_name
  }
}

resource "aws_internet_gateway" "ci_igw" {
  vpc_id = aws_vpc.ci_vpc.id

  tags = {
    Name    = "${var.project_name}-igw"
    Project = var.project_name
  }
}

resource "aws_route_table" "ci_rt" {
  vpc_id = aws_vpc.ci_vpc.id

  route {
    cidr_block = "0.0.0.0/0"
    gateway_id = aws_internet_gateway.ci_igw.id
  }

  tags = {
    Name    = "${var.project_name}-rt"
    Project = var.project_name
  }
}

resource "aws_route_table_association" "ci_rta" {
  subnet_id      = aws_subnet.ci_subnet.id
  route_table_id = aws_route_table.ci_rt.id
}

# Security group for CI runners
resource "aws_security_group" "ci_sg" {
  name_prefix = "${var.project_name}-sg-"
  vpc_id      = aws_vpc.ci_vpc.id

  # SSH access for Ansible provisioning
  ingress {
    from_port   = 22
    to_port     = 22
    protocol    = "tcp"
    cidr_blocks = ["0.0.0.0/0"]
    description = "SSH for Ansible provisioning"
  }

  # Outbound internet for package downloads
  egress {
    from_port   = 0
    to_port     = 0
    protocol    = "-1"
    cidr_blocks = ["0.0.0.0/0"]
    description = "Outbound internet access"
  }

  tags = {
    Name    = "${var.project_name}-sg"
    Project = var.project_name
  }
}

# Ubuntu AMI lookup
data "aws_ami" "ubuntu" {
  most_recent = true
  owners      = ["099720109477"] # Canonical

  filter {
    name   = "name"
    values = ["ubuntu/images/hvm-ssd/ubuntu-jammy-22.04-amd64-server-*"]
  }

  filter {
    name   = "virtualization-type"
    values = ["hvm"]
  }
}

# CI runner instances
resource "aws_instance" "ci_runner" {
  count                  = var.runner_count
  ami                    = data.aws_ami.ubuntu.id
  instance_type          = var.instance_type
  subnet_id              = aws_subnet.ci_subnet.id
  vpc_security_group_ids = [aws_security_group.ci_sg.id]

  root_block_device {
    volume_size = 30
    volume_type = "gp3"
  }

  tags = {
    Name    = "${var.project_name}-runner-${count.index + 1}"
    Project = var.project_name
    Role    = "ci-runner"
  }
}

output "runner_public_ips" {
  description = "Public IPs of CI runner instances"
  value       = aws_instance.ci_runner[*].public_ip
}

output "vpc_id" {
  description = "VPC ID"
  value       = aws_vpc.ci_vpc.id
}
