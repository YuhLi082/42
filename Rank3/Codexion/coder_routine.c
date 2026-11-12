/* ************************************************************************** */
/*                                                                            */
/*                                                        :::      ::::::::   */
/*   coder_routine.c                                    :+:      :+:    :+:   */
/*                                                    +:+ +:+         +:+     */
/*   By: yuhli <yuhli@student.42madrid.com>         +#+  +:+       +#+        */
/*                                                +#+#+#+#+#+   +#+           */
/*   Created: 2026/06/22 01:02:44 by yuhli             #+#    #+#             */
/*   Updated: 2026/06/22 01:02:44 by yuhli            ###   ########.fr       */
/*                                                                            */
/* ************************************************************************** */

#include "codexion.h"

static void	log_taken_compiling(t_sim *sim, int id)
{
	log_state(sim, id, "has taken a dongle");
	log_state(sim, id, "has taken a dongle");
	log_state(sim, id, "is compiling");
}

static int	do_compile(t_coder *coder)
{
	t_sim	*sim;

	sim = coder->sim;
	if (!acquire_dongles(coder))
		return (0);
	if (sim->stop)
	{
		release_dongles(coder);
		return (0);
	}
	log_taken_compiling(sim, coder->id);
	ms_sleep(sim, sim->cfg.time_to_compile);
	release_dongles(coder);
	if (coder->compile_count >= sim->cfg.compiles_required)
		coder->done = 1;
	check_all_done(coder);
	return (!sim->stop);
}

static int	do_debug_refactor(t_coder *coder)
{
	t_sim	*sim;

	sim = coder->sim;
	log_state(sim, coder->id, "is debugging");
	ms_sleep(sim, sim->cfg.time_to_debug);
	if (sim->stop)
		return (0);
	log_state(sim, coder->id, "is refactoring");
	ms_sleep(sim, sim->cfg.time_to_refactor);
	return (!sim->stop);
}

void	*coder_routine(void *arg)
{
	t_coder	*coder;

	coder = (t_coder *)arg;
	while (1)
	{
		if (!do_compile(coder))
			break ;
		if (!do_debug_refactor(coder))
			break ;
	}
	return (NULL);
}
