Vagrant.configure("2") do |config|

  config.vm.box = "generic/ubuntu2204"

  config.vm.box_check_update = false

  # Common VM configuration
  config.vm.provider :libvirt do |libvirt|
    libvirt.driver = "kvm"
    libvirt.cpus = 1
    libvirt.memory = 1024
    libvirt.storage_pool_name = "default"
  end

  # ---------------------------------
  # SWARM MANAGER
  # ---------------------------------

  config.vm.define "swarm-manager" do |manager|

    manager.vm.hostname = "swarm-manager"

    manager.vm.network :private_network,
      ip: "192.168.56.10"

    manager.vm.provider :libvirt do |libvirt|
      # libvirt.name = "ansible-swarm-manager"
      libvirt.cpus = 2
      libvirt.memory = 1536
    end

  end

  # ---------------------------------
  # SWARM WORKER 1
  # ---------------------------------

  config.vm.define "swarm-worker1" do |worker1|

    worker1.vm.hostname = "swarm-worker1"

    worker1.vm.network :private_network,
      ip: "192.168.56.11"

    # worker1.vm.provider :libvirt do |libvirt|
    #   # libvirt.name = "ansible-swarm-worker1"
    # end

  end

  # ---------------------------------
  # SWARM WORKER 2
  # ---------------------------------

  config.vm.define "swarm-worker2" do |worker2|

    worker2.vm.hostname = "swarm-worker2"

    worker2.vm.network :private_network,
      ip: "192.168.56.12"

    # worker2.vm.provider :libvirt do |libvirt|
    #   # libvirt.name = "ansible-swarm-worker2"
    # end

  end

end
